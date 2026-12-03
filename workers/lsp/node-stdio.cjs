const { createReadStream, createWriteStream, fstatSync } = require("node:fs");
const { Socket } = require("node:net");

// Node's child-process pipes are Unix sockets on Linux. If socket name lookup
// is denied, Node can misclassify them and expose inert process stdio streams.
// Use ordinary descriptor I/O in that case and leave working streams alone.
if (fstatSync(0).isSocket() && !(process.stdin instanceof Socket)) {
  Object.defineProperty(process, "stdin", {
    value: createReadStream(null, { fd: 0, autoClose: false }),
  });
}

if (fstatSync(1).isSocket() && !(process.stdout instanceof Socket)) {
  Object.defineProperty(process, "stdout", {
    value: createWriteStream(null, { fd: 1, autoClose: false }),
  });
}
