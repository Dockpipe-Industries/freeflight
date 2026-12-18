import { lstat, opendir, realpath } from "node:fs/promises";
import { basename, dirname, isAbsolute, join } from "node:path";
import { readBoundedBytes } from "./documents.mjs";
import { within } from "./locations.mjs";

/** Walk one checkout without following links. The caller shares the budget across scans. */
export async function* projectDirectories(root, budget, cache) {
  const pending = [root];
  while (pending.length) {
    const directory = pending.pop();
    const files = [];
    const subdirectories = [];
    let nested = false;
    const children = await opendir(directory).catch(() => {
      throw new Error("Cannot scan project directories. Check permissions or open a smaller project.");
    });
    for await (const child of children) {
      if (--budget.entries < 0)
        throw new Error("Project discovery entry limit exceeded. Open a smaller project directory.");
      if (child.name === ".git") {
        nested = directory !== root;
        continue;
      }
      const path = join(directory, child.name);
      if (child.isDirectory()) {
        if (path !== cache)
          subdirectories.push(path);
      } else {
        files.push(child);
      }
    }
    if (nested) {
      yield { directory, nested, files: [] };
      continue;
    }
    yield { directory, nested, files };
    for (const child of subdirectories)
      pending.push(child);
  }
}

/** Resolve only fixed SDK directories under an operator-provided installation. */
export async function sdkDirectory(sdk, suffix) {
  if (!isAbsolute(sdk))
    throw new Error("The PipeLang SDK must be an absolute startup path");
  const root = await realpath(sdk);
  const path = join(root, suffix);
  if (await realpath(path) !== path || !(await lstat(path)).isDirectory())
    throw new Error("Expected a regular directory inside the configured PipeLang SDK");
  return path;
}

// Only literal entry hints that match a discovered file are useful. Never evaluate CMake.
async function entryHint(directory, files, manifests, resources) {
  const manifest = join(dirname(directory), "CMakeLists.txt");
  if (basename(directory) !== "src" || !manifests.has(manifest))
    return;
  const bytes = await readBoundedBytes(manifest, Math.min(resources.maxFileBytes, 256 * 1024));
  for (const match of bytes.toString("utf8").matchAll(/--project-entry\s+"?([\w./-]+\.pipe)\b/g)) {
    const path = join(directory, match[1]);
    if (within(directory, path) && files.has(path))
      return path;
  }
}

// Standard PipeLang projects often have only subdirectories directly beneath src.
function sourceDirectory(root, file) {
  const parent = dirname(file);
  for (let directory = parent; directory !== root; directory = dirname(directory)) {
    if (basename(directory) === "src")
      return directory;
  }
  return parent;
}

/** Select project sources for the compiler's import closure, without reading parent projects. */
export async function pipeProject(root, resources) {
  const sources = [];
  const nested = [];
  const manifests = new Set();
  const budget = { entries: resources.maxDirectoryEntries };
  let remaining = resources.maxWorkspaceBytes;
  for await (const { directory, files, nested: boundary } of projectDirectories(root, budget)) {
    if (boundary)
      nested.push(directory);
    for (const file of files) {
      if (!file.isFile())
        continue;
      const path = join(directory, file.name);
      if (file.name === "CMakeLists.txt")
        manifests.add(path);
      if (!file.name.endsWith(".pipe"))
        continue;
      const { size } = await lstat(path);
      remaining -= size;
      if (sources.length >= resources.maxFiles || size > resources.maxFileBytes || remaining < 0)
        throw new Error("PipeLang discovery exceeds source limits. Open a smaller project.");
      sources.push(path);
    }
  }
  if (!sources.length)
    throw new Error("No PipeLang source files in this checkout");

  // The language server recursively reads each root. Avoid overlapping scans and nested repos.
  sources.sort();
  const sourceRoots = [];
  const directories = new Set(sources.map(file => sourceDirectory(root, file)));
  for (const directory of [...directories].sort()) {
    if (sourceRoots.some(parent => within(parent, directory)))
      continue;
    if (sourceRoots.length >= 16 || nested.some(child => within(directory, child)))
      throw new Error("PipeLang source roots cross repository or project limits. Open a smaller project.");
    sourceRoots.push(directory);
  }
  const candidates = new Set(sources);
  for (const directory of sourceRoots) {
    const entry = await entryHint(directory, candidates, manifests, resources);
    if (entry)
      return { entry, sourceRoots };
  }
  for (const name of ["Entry.pipe", "Main.pipe", "Startup.pipe"]) {
    const entry = sources.find(path => basename(path) === name);
    if (entry)
      return { entry, sourceRoots };
  }
  return { entry: sources[0], sourceRoots };
}
