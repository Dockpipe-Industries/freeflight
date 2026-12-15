import { checkoutPaths, containerPaths, mount, translate } from "./compile-paths.mjs";
import { lstat, opendir, realpath, stat } from "node:fs/promises";
import { dirname, isAbsolute, join, sep } from "node:path";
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

/** Bind external databases and optional container mounts to exact operator-selected projects. */
async function databaseForRoot(root, fallback, associations, repository) {
  if (associations.length > 16 * 5)
    throw new Error("Supply at most 16 workspace build associations");
  const configured = new Map();
  for (let index = 0; index < associations.length;) {
    const container = associations[index] === "--container";
    if (container)
      index++;
    const workspace = associations[index++];
    const build = associations[index++];
    if (!workspace || !build || !isAbsolute(workspace) || !isAbsolute(build) || configured.size >= 16)
      throw new Error("Supply up to 16 absolute C++ workspace root and build directory pairs");

    const canonical = await canonicalPath(workspace, true);
    const mappings = [];
    if (container) {
      const sourcePrefix = associations[index++];
      const buildPrefix = associations[index++];
      if (!sourcePrefix || !buildPrefix)
        throw new Error("Supply container source and build prefixes");
      mappings.push(mount(sourcePrefix, root), mount(buildPrefix, build));
      if (sourcePrefix === buildPrefix || mappings[0].style !== mappings[1].style)
        throw new Error("Supply distinct container prefixes in the same path syntax");
      mappings.sort((left, right) => right.prefix.length - left.prefix.length);
    }
    if (!canonical)
      continue;
    if (configured.has(canonical))
      throw new Error("Configure only one C++ build directory for this workspace root");
    configured.set(canonical, { database: join(build, filename), mappings });
  }
  return configured.get(root) ?? { database: fallback, mappings: [], inherited: configured.get(repository) };
}

/** Walk bounded project metadata without following directory links or indexing another repository. */
async function discover(root, cache, budget) {
  const candidates = new Set();
  const pending = [root];
  while (pending.length) {
    const directory = pending.pop();
    const children = await opendir(directory).catch(() => {
      throw new Error("Cannot scan project directories. Check permissions or configure a database explicitly.");
    });
    const subdirectories = [];
    let database;
    let boundary = false;
    for await (const child of children) {
      if (--budget.entries < 0)
        throw new Error("Compilation database discovery entry limit exceeded. Configure a build explicitly.");
      if (child.name === ".git") {
        boundary = directory !== root;
        continue;
      }
      const path = join(directory, child.name);
      if (child.name === filename)
        database = path;
      else if (child.isDirectory() && path !== cache)
        subdirectories.push(path);
    }
    if (boundary)
      continue;
    for (const child of subdirectories)
      pending.push(child);
    if (!database)
      continue;
    const path = await canonicalPath(database);
    if (!path)
      throw new Error("Broken compile_commands.json link. Regenerate the database.");
    if (!within(root, path) || within(cache, path))
      throw new Error("Discovered compile_commands.json leaves the workspace or enters the cache. Configure the external build explicitly.");
    candidates.add(path);
    if (candidates.size > 8)
      throw new Error("Too many compilation databases. Configure one build directory explicitly.");
  }
  return [...candidates].sort();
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
      typeof record.directory !== "string" || !record.directory)
    return false;

  if (record.arguments !== undefined) {
    const args = record.arguments;
    return Array.isArray(args) && args.length > 0 &&
      args.every(argument => typeof argument === "string") && args[0].length > 0;
  }

  return typeof record.command === "string" && record.command.trim().length > 0;
}

// A registered checkout is evidence only for its own files. A nested Git
// repository can have an unrelated file with the same relative name.
async function ownedSource(root, file, checked) {
  const visited = [];
  let owned = true;
  for (let directory = dirname(file); directory !== root; directory = dirname(directory)) {
    if (checked.has(directory)) {
      owned = checked.get(directory);
      break;
    }
    if (!within(root, directory) || dirname(directory) === directory)
      return false;
    visited.push(directory);
    try {
      await lstat(join(directory, ".git"));
      owned = false;
      break;
    } catch (error) {
      if (error.code !== "ENOENT")
        throw new Error("Cannot determine source repository. Check project directory permissions.");
    }
  }
  for (const directory of visited)
    checked.set(directory, owned);
  return owned;
}

async function workspaceCommands(root, records, context, mappings) {
  const checked = new Map();
  const selected = [];
  const directories = new Map();
  for (const record of records) {
    if (!validCommand(record) || (!mappings.length && !isAbsolute(record.directory)))
      throw new Error("Invalid compile command. Supply an absolute directory, file and command or arguments.");

    let paths = record;
    if (mappings.length) {
      paths = containerPaths(record, mappings);
      if (!paths.directory || !paths.file)
        continue;
    }
    if (!directories.has(paths.directory))
      directories.set(paths.directory, await canonicalPath(paths.directory, true));
    let directory = directories.get(paths.directory);
    if (!directory || (mappings.length && directory !== paths.directory))
      continue;

    // Resolve symlink/.. on disk before making any checkout identity decision.
    const path = isAbsolute(paths.file) ? paths.file : directory + sep + paths.file;
    let source = await canonicalPath(path);
    if (!source || !cppSource(source) || (mappings.length && source !== path))
      continue;

    let translations = mappings;
    const { repository, checkout } = context;
    if (!within(root, source) && repository && !mappings.length) {
      const local = checkoutPaths(repository, checkout, directory, source);
      if (!local || !within(root, local.file) ||
          !(await ownedSource(repository, source, checked)))
        continue;
      source = await canonicalPath(local.file);
      const localDirectory = await canonicalPath(local.directory, true);
      if ((localDirectory && localDirectory !== local.directory) || source !== local.file)
        continue;
      directory = localDirectory ?? directory;
      translations = [mount(repository, checkout)];
    }
    if (!within(root, source) || !(await ownedSource(root, source, checked)) ||
        !(await stat(source)).isFile())
      continue;
    if (translations.length)
      selected.push(translate(record, translations, directory, source));
    else
      selected.push({ ...record, file: source });
  }
  return selected;
}

/** Combine disjoint projects, rejecting overlapping build variants and foreign sources. */
export async function selectCommands(root, fallback, associations, context, cache) {
  if (fallback !== "auto" && !isAbsolute(fallback))
    throw new Error("Configure an absolute compilation database path or auto");

  const { repository, checkout } = context;
  const selection = await databaseForRoot(root, fallback, associations, repository);
  const budget = { entries: context.resources.maxDirectoryEntries };
  let { database, mappings } = selection;
  let candidates = [];
  if (database === "auto") {
    candidates = await discover(root, cache, budget);
    if (!candidates.length && repository && checkout === root) {
      if (selection.inherited)
        ({ database, mappings } = selection.inherited);
      else
        candidates = await discover(repository, cache, budget);
    }
  }
  if (database !== "auto") {
    const path = await canonicalPath(database);
    if (!path)
      throw new Error("Configured compilation database missing. " + guidance);
    candidates = [path];
  }

  let remaining = maximumBytes;
  const selected = [];
  const sources = new Set();
  let count = 0;
  for (const path of candidates) {
    const { records, bytes } = await readCommands(path, remaining);
    remaining -= bytes;
    count += records.length;
    if (count > context.resources.maxFiles)
      throw new Error("Compilation database exceeds maxFiles. Select a smaller project or build.");
    const commands = await workspaceCommands(root, records, context, mappings);
    if (commands.some(command => sources.has(command.file)))
      throw new Error("Multiple matching compilation databases cover the same source. Configure one build directory explicitly.");
    for (const command of commands) {
      sources.add(command.file);
      selected.push(command);
    }
  }
  if (selected.length)
    return { selected, skipped: count - selected.length };
  if (!count)
    throw new Error("No compile commands found. " + guidance);
  throw new Error("No usable in-workspace sources. Check for stale checkout paths or container-only " +
    "source and working directories. Supply --container mappings or host-visible paths. " + guidance);
}
