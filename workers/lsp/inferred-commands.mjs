import { realpath, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { sdkDirectory } from "./project-discovery.mjs";

// clangd can choose a newer C-only GCC. Follow the host's actual compiler symlink
// without invoking the driver or using paths supplied by a compilation database.
async function systemToolchain() {
  if (process.platform !== "linux")
    return;
  try {
    const compiler = await realpath("/usr/bin/c++");
    const match = compiler.match(/^\/usr\/bin\/([\w-]+-linux-gnu\w*)-g\+\+-(\d+)$/);
    if (!match)
      return;
    const [, target, version] = match;
    const directory = join("/usr/lib/gcc", target, version);
    const header = join("/usr/include/c++", version, "cstddef");
    if ((await stat(directory)).isDirectory() && (await stat(header)).isFile())
      return "--gcc-install-dir=" + directory;
  } catch {
    // Other installations retain clangd's default toolchain discovery.
  }
}

/** Match native system C++ commands only. Preserve explicit toolchains and target flags. */
export async function matchHostCompiler(records) {
  const flag = await systemToolchain();
  if (!flag)
    return;
  for (const record of records) {
    const command = record.arguments?.join(" ") ?? record.command;
    if ((record.arguments && record.arguments[0] !== "/usr/bin/c++") ||
        !command.startsWith("/usr/bin/c++ ") ||
        /(?:@|--?target|--?sysroot|-isysroot|--gcc-|-stdlib|-nostdinc|-m32|-m64|-B)/.test(command))
      continue;
    if (record.arguments)
      record.arguments = [record.arguments[0], flag, ...record.arguments.slice(1)];
    else
      record.command = command.replace("/usr/bin/c++ ", "/usr/bin/c++ " + flag + " ");
  }
}

/** Supply clangd with conservative translation units when no build metadata exists. */
export async function inferCommands(root, sources, sdk) {
  const flags = [];
  const toolchain = await systemToolchain();
  if (toolchain)
    flags.push(toolchain);
  for (const directory of [root, join(root, "include"), join(root, "src")])
    flags.push("-I" + directory);
  if (sdk) {
    for (const suffix of ["sdk/pipeview/model/native/include", "modules/json/include"])
      flags.push("-I" + await sdkDirectory(sdk, suffix));
  }

  const selected = [];
  let remaining = 32 * 1024 * 1024 - 1;
  for (const file of sources.sort()) {
    const compiler = file.endsWith(".c") ? ["clang", "-std=c17"] : ["clang++", "-std=c++20"];
    const record = { directory: dirname(file), file, arguments: [...compiler, ...flags, "-c", file] };
    remaining -= Buffer.byteLength(JSON.stringify(record)) + 1;
    if (remaining < 0)
      throw new Error("Inferred compile commands exceed 32 MiB. Open a smaller project.");
    selected.push(record);
  }
  return { selected, skipped: 0, inferred: true };
}
