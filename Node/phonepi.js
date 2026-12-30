const fs = require("fs");
const http = require("http");
const os = require("os");
const WebSocket = require("ws");

const PORT = Number(process.env.PORT) || 5000;
const SENSORS = [
  "accelerometer",
  "gyroscope",
  "magnetometer",
  "orientation",
  "stepcounter",
  "thermometer",
  "lightsensor",
  "proximity",
  "geolocation",
];

function localAddress() {
  const addresses = Object.values(os.networkInterfaces()).flat();
  const found = addresses.find(a => a.family === "IPv4" && !a.internal);
  return found ? found.address : "127.0.0.1";
}

const servers = new Map(
  SENSORS.map(sensor => {
    const server = new WebSocket.Server({ noServer: true, maxPayload: 1024 * 1024 });
    server.on("connection", socket => {
      const writeStream = fs.createWriteStream(`${sensor}.txt`, { flags: "a" });
      socket.on("message", message => {
        console.log(`Received message => ${message}`);
        writeStream.write(message + "\n");
      });
      socket.on("error", error => console.error(`${sensor}: ${error.message}`));
      socket.on("close", () => writeStream.end());
    });
    return [sensor, server];
  })
);

const httpServer = http.createServer();

httpServer.on("upgrade", (request, socket, head) => {
  // The apps connect to either "/sensor" or "//sensor".
  const sensor = request.url.split("?")[0].replace(/^\/+/, "");
  const server = servers.get(sensor);
  if (!server) {
    socket.destroy();
    return;
  }
  server.handleUpgrade(request, socket, head, ws => server.emit("connection", ws, request));
});

httpServer.listen(PORT, "0.0.0.0", () => {
  const address = localAddress();
  console.log(`Please enter ${address}:${PORT} in the app [PhonePi] or just ${address} [PhonePi+]`);
});
