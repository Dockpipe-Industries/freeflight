import { posix, relative, resolve, win32 } from "node:path";
import { within } from "./locations.mjs";

const guidance = "Cannot safely translate compile command. Export arguments with explicit source and include paths.";

/** A startup mount describes a foreign namespace. Never probe its paths on the host. */
export function mount(prefix, destination) {
  const style = posix.isAbsolute(prefix) ? posix : win32;
  if (!style.isAbsolute(prefix) || prefix === style.parse(prefix).root ||
      style.normalize(prefix) !== prefix || prefix.endsWith(style.sep))
    throw new Error("Supply normalized absolute container source and build prefixes below the filesystem root");
  return { prefix, destination, style };
}

function mappedPath(path, mappings) {
  for (const { prefix, destination, style } of mappings) {
    if (!style.isAbsolute(path))
      continue;
    const suffix = style.relative(prefix, path);
    if (style.isAbsolute(suffix) || suffix === ".." || suffix.startsWith(".." + style.sep))
      continue;
    const target = resolve(destination, ...suffix.split(style.sep));
    if (!within(destination, target))
      throw new Error(guidance);
    return target;
  }
}

/** Accept simple compiler command lines only. Never evaluate a shell or guess escape rules. */
function compilerArguments(record) {
  if (record.arguments)
    return record.arguments;
  const args = [];
  let token = "";
  let started = false;
  let quote;
  for (const character of record.command) {
    if (character === "\\" || character === "`" || character === "$")
      throw new Error(guidance);
    if (quote) {
      if (character === quote)
        quote = undefined;
      else
        token += character;
    } else if (character === '"' || character === "'") {
      started = true;
      quote = character;
    } else if (/\s/.test(character)) {
      if (started)
        args.push(token);
      started = false;
      token = "";
    } else {
      started = true;
      token += character;
    }
  }
  if (quote)
    throw new Error(guidance);
  if (started)
    args.push(token);
  return args;
}

/** Rewrite path operands only, preserving unrelated flags and requiring an explicit input. */
export function translate(record, mappings, directory, source) {
  let input = false;
  const original = compilerArguments(record);
  const separatePath = new Set(["-I", "/I", "-isystem", "-iquote", "-include", "-idirafter", "--sysroot", "-o"]);
  const style = mappings[0].style;
  const args = original.map((argument, index) => {
    if (argument === record.file || mappedPath(argument, mappings) === source) {
      input = true;
      return source;
    }
    if (argument.startsWith("@"))
      throw new Error(guidance);
    const separate = separatePath.has(original[index - 1]);
    const option = separate ? "" : argument.match(/^(?:-isystem|-iquote|-idirafter|-I|\/I|--sysroot=)/)?.[0] ?? "";
    const operand = argument.slice(option.length);
    let target = mappedPath(operand, mappings);
    if (!target && (option || separate) && operand && !style.isAbsolute(operand))
      target = mappedPath(style.resolve(record.directory, operand), mappings);
    if (target)
      return option + target;
    if (mappings.some(({ prefix, style }) => argument.includes(prefix + style.sep)))
      throw new Error(guidance);
    return argument;
  });
  if (!input)
    throw new Error(guidance);
  return { directory, file: source, arguments: args };
}

/** Resolve both ends of a container command using only the operator's mount pair. */
export function containerPaths(record, mappings) {
  const style = mappings[0].style;
  if (!style.isAbsolute(record.directory))
    throw new Error("Container command needs an absolute working directory");
  const directory = mappedPath(record.directory, mappings);
  const file = mappedPath(style.resolve(record.directory, record.file), mappings);
  return { directory, file };
}

/** Map an existing canonical file from the verified main checkout to its linked checkout. */
export function checkoutPaths(repository, checkout, directory, file) {
  if (!within(repository, file))
    return undefined;
  const destination = resolve(checkout, relative(repository, file));
  const working = within(repository, directory) ? resolve(checkout, relative(repository, directory)) : directory;
  return { directory: working, file: destination };
}
