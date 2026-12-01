// The pinned upstream CLI may connect only to its assigned loopback adapter.
const net = require("node:net");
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
process.argv = [process.execPath,bundle,state,"--settings",settings,"--vault",vault,"fetch","--force"];
require(bundle);
