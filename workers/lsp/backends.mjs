import { constants } from "node:fs";
import { access, mkdir, realpath, rename, rm, stat, writeFile } from "node:fs/promises";
import { createHash, randomUUID } from "node:crypto";
import { dirname, isAbsolute, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { within } from "./locations.mjs";
import { cppSource, selectCommands } from "./compilation-database.mjs";
import { pipeProject, sdkDirectory } from "./project-discovery.mjs";

const disabledExecutables = fileURLToPath(new URL("./no-executable-search", import.meta.url));
const nodeStdio = fileURLToPath(new URL("./node-stdio.cjs", import.meta.url));

async function nodeServerArgs(server) {
  if (process.platform !== "linux")
    return [server, "--stdio"];

  await requireFile(nodeStdio, "FreeFlight Node stdio adapter");
  return ["--require", nodeStdio, server, "--stdio"];
}

function isolatedEnvironment() {
  const environment = { PATH: disabledExecutables };
  for (const name of ["SystemRoot", "WINDIR", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL"]) {
    if (process.env[name] !== undefined)
      environment[name] = process.env[name];
  }
  if (process.platform === "win32")
    environment.NoDefaultCurrentDirectoryInExePath = "1";
  return environment;
}

async function requireFile(path, label, executable = false) {
  if (!path || !isAbsolute(path))
    throw new Error(`Configure an absolute ${label} path`);

  try {
    if (!(await stat(path)).isFile())
      throw new Error();
    await access(path, executable ? constants.X_OK : constants.R_OK);
  } catch {
    throw new Error(`The configured ${label} is missing or inaccessible`);
  }
}

async function requireWorkspacePath(root, path, isDirectory) {
  if (!path || !isAbsolute(path))
    throw new Error("Configure absolute PipeLang entry and source root paths");

  const candidate = await realpath(path);
  const info = await stat(candidate);
  if (!within(root, candidate) || (isDirectory ? !info.isDirectory() : !info.isFile()))
    throw new Error("PipeLang entry and source roots must be within the selected workspace");
  return candidate;
}

async function clangdDatabase(root, database, cache, associations, context) {
  if (!cache || !isAbsolute(cache))
    throw new Error("Configure an absolute clangd cache path");

  let sdk;
  if (associations[0] === "--sdk") {
    sdk = associations[1];
    if (!sdk || !isAbsolute(sdk))
      throw new Error("Expected an absolute SDK directory after --sdk");
    associations = associations.slice(2);
  }
  const { selected, skipped, inferred } = await selectCommands(root, database, associations, context, cache, sdk);
  const entry = selected[0].file;
  const payload = JSON.stringify(selected);
  if (Buffer.byteLength(payload) > 32 * 1024 * 1024)
    throw new Error("Prepared compilation database exceeds 32 MiB. Open a smaller project.");
  const digest = createHash("sha256").update(root).digest("hex");
  const directory = join(cache, digest);
  await mkdir(directory, { recursive: true, mode: 0o700 });
  const temporary = join(directory, randomUUID());
  try {
    await writeFile(temporary, payload, { mode: 0o600 });
    await rename(temporary, join(directory, "compile_commands.json"));
  } finally {
    await rm(temporary, { force: true });
  }
  return { directory, entry, skipped, inferred };
}

export function languageId(language, file) {
  if (language === "cpp")
    return file.endsWith(".c") ? "c" : "cpp";
  return language;
}

export function sourceFile(language, file) {
  if (language === "cpp")
    return cppSource(file);
  if (language === "python")
    return /\.pyi?$/.test(file);
  return file.endsWith(".pipe");
}

export async function configureBackend(language, args, root, context) {
  const env = isolatedEnvironment();
  if (language === "python") {
    await requireFile(args[0], "Pyright language-server module");
    if (args.length !== 1)
      throw new Error("Python takes one Pyright language-server module path");

    const pythonSettings = {
      python: { pythonPath: join(disabledExecutables, "python") },
      "python.analysis": {
        diagnosticMode: "workspace",
        autoSearchPaths: true,
        enablePytestSupport: false,
      },
      pyright: { disableOrganizeImports: true },
    };
    return {
      name: "Pyright",
      executable: process.execPath,
      args: await nodeServerArgs(args[0]),
      env,
      settings: pythonSettings,
      coverage: "workspace-static-imports",
    };
  }

  if (language === "cpp") {
    if (args.length < 3)
      throw new Error("C++ takes clangd, a compilation database and a cache path");

    await requireFile(args[0], "clangd executable", true);
    const { directory, entry, skipped, inferred } = await clangdDatabase(root, args[1], args[2], args.slice(3), context);
    env.XDG_CACHE_HOME = directory;
    return {
      name: "clangd",
      executable: args[0],
      args: ["--enable-config=false", "--background-index", "--pch-storage=memory",
             "--log=error", "-j=2", `--compile-commands-dir=${directory}`],
      env,
      entry,
      coverage: inferred ? "inferred-commands" : "compilation-database",
      skipped,
    };
  }

  if (language === "pipelang") {
    const automatic = args.length === 2 || args[2] === "auto";
    if (automatic && args.length > 3 && !(args.length === 5 && args[3] === "--sdk"))
      throw new Error("PipeLang auto accepts only an optional --sdk directory");
    if (!automatic && (args.length < 4 || args.length > 19))
      throw new Error("PipeLang takes a server, compiler, entry and 1–16 source roots");

    await requireFile(args[0], "PipeLang language-server module");
    await requireFile(args[1], "pipelang-modelc executable", true);
    let entry;
    let sourceRoots;
    if (automatic) {
      ({ entry, sourceRoots } = await pipeProject(root, context.resources));
    } else {
      entry = await requireWorkspacePath(root, args[2], false);
      sourceRoots = await Promise.all(args.slice(3).map(path => requireWorkspacePath(root, path, true)));
    }
    if (!sourceFile(language, entry) || !sourceRoots.some((sourceRoot) => within(sourceRoot, entry)))
      throw new Error("The PipeLang entry must be a .pipe file in one of the configured source roots");

    const compilerRoots = [...sourceRoots];
    if (automatic && args[3] === "--sdk")
      compilerRoots.push(await sdkDirectory(args[4], "sdk/libraries"));

    env.PATH = dirname(args[1]);
    return {
      name: "PipeLang",
      executable: process.execPath,
      args: await nodeServerArgs(args[0]),
      env,
      entry,
      sourceRoots,
      options: {
        executablePath: args[1],
        entryUri: pathToFileURL(entry).href,
        sourceRoots: compilerRoots,
        timeoutMs: 12_000,
        maxOutputBytes: 4 * 1024 * 1024,
      },
      coverage: automatic ? "discovered-import-closure" : "explicit-import-closure",
    };
  }

  throw new Error("Unsupported LSP worker language");
}
