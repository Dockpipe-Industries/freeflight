import { opendir, realpath, stat } from "node:fs/promises";
import { isAbsolute, join, sep } from "node:path";
import { readBoundedBytes } from "./documents.mjs";
import { within } from "./locations.mjs";

const maximumBytes = 32 * 1024 * 1024;
const filename = "compile_commands.json";
const guidance = "Generate compile_commands.json for this checkout with " +
  "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON or configure its absolute build directory at startup.";

/** Recognize source and header paths supported by the C++ document adapter. */
export function cppSource(file) {
  return /\.(?:c|cc|cpp|cxx|h|hh|hpp|hxx|ipp|ixx|cppm|m|mm)$/i.test(file);
}

async function canonicalPath(path, directory = false) {
  try {
    const canonical = await realpath(path);
    if (directory && !(await stat(canonical)).isDirectory())
      return undefined;
    return canonical;
  } catch (error) {
    if (error.code === "ENOENT" || error.code === "ENOTDIR")
      return undefined;
    throw new Error("Cannot resolve a compilation database path. Check permissions and symlinks.");
  }
}

/** Only an exact startup association overrides the default, even if its build is missing. */
async function databaseForRoot(root, fallback, associations) {
  if (associations.length % 2 || associations.length > 32 || !associations.every(isAbsolute))
    throw new Error("Supply up to 16 absolute C++ workspace root and build directory pairs");

  let match;
  for (let index = 0; index < associations.length; index += 2) {
    if (await canonicalPath(associations[index]) !== root)
      continue;
    if (match)
      throw new Error("Configure only one C++ build directory for this workspace root");
    match = join(associations[index + 1], filename);
  }
  return match ?? fallback;
}

/** Inspect common CMake layouts without walking parents, sibling checkouts or arbitrary subtrees. */
async function discover(root) {
  const candidates = new Set();
  async function inspect(directory) {
    const path = await canonicalPath(join(directory, filename));
    if (!path)
      return;
    if (!within(root, path))
      throw new Error("Discovered compile_commands.json leaves the workspace. Configure the external build explicitly.");
    candidates.add(path);
    if (candidates.size > 8)
      throw new Error("Too many compilation databases. Configure one build directory explicitly.");
  }

  await inspect(root);
  await inspect(join(root, "bin", ".local", "build"));
  for (const layout of ["build", "out/build"]) {
    const directory = await canonicalPath(join(root, layout), true);
    if (!directory)
      continue;
    if (!within(root, directory))
      throw new Error("CMake build directory leaves the workspace. Configure the external build explicitly.");

    await inspect(directory);
    let count = 0;
    const children = await opendir(directory).catch(() => {
      throw new Error("Cannot scan the CMake build directory. Check permissions or configure a database.");
    });
    for await (const child of children) {
      if (++count > 256)
        throw new Error("CMake discovery entry limit exceeded. Configure one build directory explicitly.");
      if (child.isDirectory())
        await inspect(join(directory, child.name));
    }
  }
  return candidates;
}

async function readCommands(path, remaining) {
  let payload;
  try {
    payload = await readBoundedBytes(path, remaining);
  } catch {
    throw new Error("Compilation database unreadable, changed or over the combined 32 MiB limit. Check the build directory.");
  }

  let records;
  try {
    records = JSON.parse(payload.toString("utf8"));
  } catch {
    throw new Error("Invalid compile_commands.json. Regenerate the compilation database.");
  }
  if (!Array.isArray(records))
    throw new Error("Expected an array in compile_commands.json. Regenerate the compilation database.");
  return { records, bytes: payload.length };
}

function validCommand(record) {
  if (typeof record?.file !== "string" || !record.file ||
      typeof record.directory !== "string" || !isAbsolute(record.directory))
    return false;

  if (record.arguments !== undefined) {
    const args = record.arguments;
    return Array.isArray(args) && args.length > 0 &&
      args.every(argument => typeof argument === "string") && args[0].length > 0;
  }

  return typeof record.command === "string" && record.command.trim().length > 0;
}

async function workspaceCommands(root, records) {
  const selected = [];
  const directories = new Map();
  for (const record of records) {
    if (!validCommand(record))
      throw new Error("Invalid compile command. Supply an absolute directory, file and command or arguments.");

    // Resolve a symlinked working directory before interpreting relative parent segments.
    if (!directories.has(record.directory))
      directories.set(record.directory, await canonicalPath(record.directory, true));
    const directory = directories.get(record.directory);
    if (!directory)
      continue;

    // Preserve symlink/.. components for the filesystem. Lexical normalization
    // could otherwise turn an external file into an unrelated in-root path.
    const path = isAbsolute(record.file) ? record.file : `${directory}${sep}${record.file}`;
    const source = await canonicalPath(path);
    if (!source || !within(root, source) || !cppSource(source))
      continue;

    try {
      if ((await stat(source)).isFile())
        selected.push({ ...record, file: source });
    } catch {
      throw new Error("Cannot inspect a compilation database source. Check permissions and regenerate the database.");
    }
  }
  return selected;
}

/** Select a single usable database for a trusted, canonical workspace. Never rebase foreign paths. */
export async function selectCommands(root, fallback, associations) {
  if (fallback !== "auto" && !isAbsolute(fallback))
    throw new Error("Configure an absolute compilation database path or auto");

  const database = await databaseForRoot(root, fallback, associations);
  let candidates;
  if (database === "auto") {
    candidates = await discover(root);
  } else {
    const path = await canonicalPath(database);
    if (!path)
      throw new Error("Configured compilation database missing. " + guidance);
    candidates = [path];
  }

  let remaining = maximumBytes;
  let selected;
  let hasRecords = false;
  for (const path of candidates) {
    const { records, bytes } = await readCommands(path, remaining);
    remaining -= bytes;
    hasRecords ||= records.length > 0;
    const commands = await workspaceCommands(root, records);
    if (!commands.length)
      continue;
    if (selected)
      throw new Error("Multiple matching compilation databases. Configure one build directory explicitly.");
    selected = commands;
  }

  if (selected)
    return selected;
  if (!hasRecords)
    throw new Error("No compile commands found. " + guidance);
  throw new Error("No usable in-workspace sources. Check for stale checkout paths or container-only " +
    "source and working directories. Use host-visible paths. " + guidance);
}
