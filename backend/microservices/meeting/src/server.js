const app = require('./app');
const { createEurekaClient, APP_NAME } = require('./config/eureka');

// PORT comes from the environment so that several instances can be started:
//   PORT=8083 npm start   and   PORT=8093 npm start
const PORT = Number(process.env.PORT || 8083);

const server = app.listen(PORT, () => {
  console.log(`meeting microservice running on http://localhost:${PORT}`);
  console.log(`Swagger UI: http://localhost:${PORT}/swagger-ui`);

  // ---- Register in Eureka once the HTTP server is up ----
  const eurekaClient = createEurekaClient(PORT);

  eurekaClient.logger.level('info');
  eurekaClient.start((error) => {
    if (error) {
      console.error('Eureka registration failed:', error.message || error);
    } else {
      console.log(`${APP_NAME} registered in Eureka (instance port ${PORT})`);
    }
  });

  // ---- Unregister from Eureka on shutdown (Ctrl+C / kill) ----
  const shutdown = () => {
    console.log('Shutting down: unregistering from Eureka...');
    eurekaClient.stop(() => server.close(() => process.exit(0)));
    setTimeout(() => process.exit(0), 3000).unref();
  };
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
});
