// Eureka client configuration for the MEETING microservice.
// Registers the service in the Eureka server (default: http://localhost:8761/eureka)
// and unregisters it on shutdown.
const { Eureka } = require('eureka-js-client');

const APP_NAME = 'MEETING';
const HOST_NAME = process.env.HOST_NAME || 'localhost';
const IP_ADDR = process.env.IP_ADDR || '127.0.0.1';
const EUREKA_HOST = process.env.EUREKA_HOST || 'localhost';
const EUREKA_PORT = Number(process.env.EUREKA_PORT || 8761);

function createEurekaClient(port) {
  const baseUrl = `http://${HOST_NAME}:${port}`;

  return new Eureka({
    instance: {
      app: APP_NAME,
      // must be unique per instance -> includes the port so several instances can run
      instanceId: `${HOST_NAME}:meeting:${port}`,
      hostName: HOST_NAME,
      ipAddr: IP_ADDR,
      port: { $: port, '@enabled': true },
      vipAddress: 'meeting',
      statusPageUrl: `${baseUrl}/info`,
      healthCheckUrl: `${baseUrl}/health`,
      homePageUrl: baseUrl,
      dataCenterInfo: {
        '@class': 'com.netflix.appinfo.InstanceInfo$DefaultDataCenterInfo',
        name: 'MyOwn',
      },
    },
    eureka: {
      host: EUREKA_HOST,
      port: EUREKA_PORT,
      servicePath: '/eureka/apps/',
      // heartbeat every 30 s (Eureka default), registry refreshed every 30 s
      heartbeatInterval: 30000,
      registryFetchInterval: 30000,
    },
  });
}

module.exports = { createEurekaClient, APP_NAME };
