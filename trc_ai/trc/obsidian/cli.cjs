// The pinned upstream CLI may connect only to its assigned loopback adapter.
const net = require("node:net");
const { promises: fs } = require("node:fs");
const [bundle, state, settings, vault, remote] = process.argv.slice(2);
const connect = net.Socket.prototype.connect;
const allowed = new URL(remote);

net.Socket.prototype.connect = function (...args) {
  const options = Array.isArray(args[0]) ? args[0][0] : args[0];
  if (typeof options !== "object" || options.host !== "127.0.0.1" ||
      String(options.port) !== allowed.port) {
    throw new Error("LiveSync network destination is forbidden");
  }
  return connect.apply(this, args);
};
// Node disables descriptor-based timestamp updates under --permission.
// Use the permission-checked path API to retain upstream note timestamps.
const open = fs.open;
fs.open = async function (filename, ...args) {
  const file = await open.call(this,filename,...args);
  file.utimes = (access, modification) => fs.utimes(filename,access,modification);
  return file;
};
process.argv = [process.execPath,bundle,state,"--settings",settings,"--vault",vault,"fetch","--force"];
require(bundle);
