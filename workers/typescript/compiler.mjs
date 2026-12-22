// SPDX-License-Identifier: Apache-2.0
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { serverFS } from "typescript/fs";
import {
  API,
  DiagnosticCategory,
  flattenDiagnosticMessage,
  ModuleKind,
  ModuleResolutionKind,
  ScriptTarget,
} from "typescript/sync";

const modules = fileURLToPath(new URL("./node_modules/", import.meta.url));
const platformPackage = "typescript-" + process.platform + "-" + process.arch;
export const library = path.join(modules, "@typescript", platformPackage, "lib");
const executable = path.join(library, process.platform === "win32" ? "tsc.exe" : "tsc");

/** One synchronous native compiler session per open worker. */
export class Compiler {
  constructor(worker) {
    fs.accessSync(executable, fs.constants.X_OK);
    this.worker = worker;
    this.api = new API({
      cwd: worker.root,
      tsserverPath: executable,
      runExternalCode: false,
      fs: {
        readFile: this.#callback(undefined, (file) => this.#read(file)),
        fileExists: this.#callback(false, (file) => this.#exists(file, false)),
        directoryExists: this.#callback(false, (dir) => this.#exists(dir, true)),
        getAccessibleEntries: this.#callback({ files: [], directories: [] },
          (dir) => this.entries(dir)),
        realpath: this.#callback(serverFS.identity, (file) => {
          if (worker.allowed(file)) return worker.resolve(file, true);
          return serverFS.identity;
        }),
        stat: serverFS.fakeStat,
        writeFile: serverFS.error,
        removeFile: serverFS.error,
      },
    });
  }

  /** Finish the native callback exchange before propagating structured worker errors. */
  #callback(fallback, operation) {
    return (name) => {
      if (this.failure) return fallback;
      try {
        return operation(path.normalize(name));
      } catch (error) {
        this.failure = error;
        return fallback;
      }
    };
  }

  #request(operation) {
    this.failure = undefined;
    try {
      const result = operation();
      if (this.failure) throw this.failure;
      return result;
    } catch (error) {
      throw this.failure ?? error;
    }
  }

  #exists(file, directory) {
    if (this.project) this.worker.trackResolution(this.project, file, directory);
    if (!this.worker.allowed(file)) return false;
    const stat = fs.statSync(file);
    return directory ? stat.isDirectory() : stat.isFile();
  }

  #read(file) {
    if (this.project)
      this.worker.trackResolution(this.project, file, path.basename(file) === "package.json");
    if (!this.worker.allowed(file)) return undefined;
    const text = this.worker.read(file);
    if (this.project && text !== undefined)
      this.project.inputs.set(file, this.worker.version(file));
    return text;
  }

  /** List authorized entries while charging the shared discovery budget. */
  entries(directory) {
    const files = [];
    const directories = [];
    if (!this.#exists(directory, true)) return { files, directories };
    const handle = fs.opendirSync(directory);
    try {
      for (let entry; (entry = handle.readSync()) !== null;) {
        this.worker.checkResource("maxDirectoryEntries", directory, ++this.worker.directoryEntries);
        if (entry.isDirectory()) directories.push(entry.name);
        else if (entry.isFile()) files.push(entry.name);
      }
    } finally {
      handle.closeSync();
    }
    return { files, directories };
  }

  /** Reparse inherited settings and discover configured sources through bounded callbacks. */
  parse(config, file) {
    if (!config) {
      return {
        options: {
          allowJs: true,
          checkJs: true,
          target: ScriptTarget.ES2022,
          module: ModuleKind.NodeNext,
          moduleResolution: ModuleResolutionKind.NodeNext,
        },
        fileNames: [file],
      };
    }
    const parsed = this.#request(() => this.api.parseConfigFile(config));
    const fatal = parsed.errors.filter((diagnostic) => diagnostic.code !== 18003);
    if (fatal.length)
      throw new Error(fatal.map((diagnostic) => flattenDiagnosticMessage(diagnostic, "\n")).join("\n"));
    parsed.fileNames = parsed.fileNames.map((name) => path.normalize(name));
    return parsed;
  }

  /** Reuse a program only while every compiler input still matches its analyzed version. */
  diagnostics(project, file) {
    this.project = project;
    try {
      for (const [name, version] of project.inputs) {
        if (this.worker.version(name) !== version) {
          project.program.dispose();
          project.program = undefined;
          project.inputs.clear();
          break;
        }
      }
      if (!project.program) {
        project.program = this.#request(() => this.api.createProgram(project.files, project.options));
      }
      const diagnostics = this.#request(() => [
        ...project.program.getSyntacticDiagnostics(file),
        ...project.program.getSemanticDiagnostics(file),
      ]);
      return diagnostics.map((diagnostic) => ({
        code: diagnostic.code,
        severity: DiagnosticCategory[diagnostic.category].toLowerCase(),
        message: flattenDiagnosticMessage(diagnostic, "\n"),
        ...(diagnostic.fileName && {
          file: this.worker.resolve(diagnostic.fileName, true),
          range: { start: diagnostic.startPosition, end: diagnostic.endPosition },
        }),
      })).sort((left, right) =>
        (left.range?.start.line ?? 0) - (right.range?.start.line ?? 0) || left.code - right.code,
      );
    } catch (error) {
      // A failed native request may have populated only part of the input map.
      project.program?.dispose();
      project.program = undefined;
      project.inputs.clear();
      throw error;
    } finally {
      this.project = undefined;
    }
  }

  /** Release the native session and its child process on workspace close. */
  close() {
    this.api.close();
  }
}
