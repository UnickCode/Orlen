import express, { type Express, type Request, type Response } from "express";
import cors from "cors";
import pinoHttp from "pino-http";
import http from "http";
import router from "./routes";
import { logger } from "./lib/logger";

const DJANGO_PORT = 8000;

const app: Express = express();

app.use(
  pinoHttp({
    logger,
    serializers: {
      req(req) {
        return {
          id: req.id,
          method: req.method,
          url: req.url?.split("?")[0],
        };
      },
      res(res) {
        return {
          statusCode: res.statusCode,
        };
      },
    },
  }),
);
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use("/api", router);

// Forward everything else to Django
app.use((req: Request, res: Response) => {
  const options: http.RequestOptions = {
    hostname: "127.0.0.1",
    port: DJANGO_PORT,
    path: req.url,
    method: req.method,
    headers: {
      ...req.headers,
      host: `127.0.0.1:${DJANGO_PORT}`,
    },
  };

  const proxy = http.request(options, (djangoRes) => {
    res.status(djangoRes.statusCode ?? 502);
    Object.entries(djangoRes.headers).forEach(([k, v]) => {
      if (v !== undefined) res.setHeader(k, v);
    });
    djangoRes.pipe(res, { end: true });
  });

  proxy.on("error", () => {
    res.status(502).send("Django backend unavailable");
  });

  req.pipe(proxy, { end: true });
});

export default app;
