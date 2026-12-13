const { app, BrowserWindow, Menu, protocol, shell, dialog, session } = require("electron");
const fs = require("fs");
const path = require("path");

const SCHEME = "cellid";
const HOST = "app";
const RENDERER = app.isPackaged
  ? path.join(process.resourcesPath, "renderer")
  : path.join(__dirname, "renderer");
const DEV_ICON = path.join(__dirname, "build", "icon.png");

protocol.registerSchemesAsPrivileged([
  {
    scheme: SCHEME,
    privileges: {
      standard: true,
      secure: true,
      supportFetchAPI: true,
      corsEnabled: true,
      serviceWorkers: true,
    },
  },
]);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".webmanifest": "application/manifest+json; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
};

function safePath(url) {
  let pathname = decodeURIComponent(new URL(url).pathname);
  if (!pathname || pathname === "/") pathname = "/index.html";
  if (pathname.endsWith("/")) pathname += "index.html";
  const resolved = path.resolve(RENDERER, `.${pathname}`);
  if (resolved !== RENDERER && !resolved.startsWith(RENDERER + path.sep)) return null;
  return resolved;
}

function registerProtocol() {
  protocol.handle(SCHEME, async (request) => {
    const file = safePath(request.url);
    if (!file) return new Response("Forbidden", { status: 403 });
    try {
      const body = await fs.promises.readFile(file);
      const type = MIME[path.extname(file).toLowerCase()] || "application/octet-stream";
      return new Response(body, {
        status: 200,
        headers: {
          "Content-Type": type,
          "Cache-Control": "no-cache",
          "Content-Security-Policy":
            "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; " +
            "img-src 'self' data:; connect-src 'self'; media-src 'self'; " +
            "frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
        },
      });
    } catch (error) {
      if (error.code === "ENOENT") return new Response("Not found", { status: 404 });
      return new Response("Server error", { status: 500 });
    }
  });
}

function createMenu() {
  const isMac = process.platform === "darwin";
  const template = [
    ...(isMac
      ? [{
          label: app.name,
          submenu: [
            { role: "about", label: "À propos de CELL-ID AI" },
            { type: "separator" },
            { role: "hide", label: "Masquer CELL-ID AI" },
            { role: "hideOthers", label: "Masquer les autres" },
            { role: "unhide", label: "Tout afficher" },
            { type: "separator" },
            { role: "quit", label: "Quitter CELL-ID AI" },
          ],
        }]
      : []),
    {
      label: "Fichier",
      submenu: [
        { label: "Tableau de bord", accelerator: "CmdOrCtrl+1", click: () => navigate("#/dashboard") },
        { label: "Nouvelle analyse", accelerator: "CmdOrCtrl+2", click: () => navigate("#/analyses/new") },
        { label: "Nouveau profil", accelerator: "CmdOrCtrl+3", click: () => navigate("#/profiles/new") },
        { label: "Laboratoire de scénarios", accelerator: "CmdOrCtrl+4", click: () => navigate("#/lab") },
        { type: "separator" },
        { label: "Imprimer / Rapport PDF", accelerator: "CmdOrCtrl+P", click: () => mainWindow && mainWindow.webContents.print() },
        ...(isMac ? [] : [{ type: "separator" }, { role: "quit", label: "Quitter" }]),
      ],
    },
    {
      label: "Édition",
      submenu: [
        { role: "undo", label: "Annuler" },
        { role: "redo", label: "Rétablir" },
        { type: "separator" },
        { role: "cut", label: "Couper" },
        { role: "copy", label: "Copier" },
        { role: "paste", label: "Coller" },
        { role: "selectAll", label: "Tout sélectionner" },
      ],
    },
    {
      label: "Affichage",
      submenu: [
        { role: "reload", label: "Recharger" },
        { role: "toggleDevTools", label: "Outils de développement" },
        { type: "separator" },
        { role: "resetZoom", label: "Taille réelle" },
        { role: "zoomIn", label: "Agrandir" },
        { role: "zoomOut", label: "Réduire" },
        { type: "separator" },
        { role: "togglefullscreen", label: "Plein écran" },
      ],
    },
    {
      label: "Fenêtre",
      submenu: [
        { role: "minimize", label: "Réduire" },
        { role: "zoom", label: "Agrandir la fenêtre" },
        ...(isMac ? [{ type: "separator" }, { role: "front", label: "Tout ramener au premier plan" }] : []),
      ],
    },
    {
      role: "help",
      label: "Aide",
      submenu: [
        {
          label: "Livrables du projet",
          click: () => shell.openExternal("https://mamadoukolykeita-arch.github.io/cellid-ai/"),
        },
        {
          label: "Code source (GitHub)",
          click: () => shell.openExternal("https://github.com/mamadoukolykeita-arch/cellid-ai"),
        },
        {
          label: "Limites et éthique",
          click: () => navigate("#/data"),
        },
      ],
    },
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

let mainWindow = null;
const SMOKE = process.env.CELLID_SMOKE === "1";

function navigate(hash) {
  if (mainWindow) mainWindow.loadURL(`${SCHEME}://${HOST}/${hash}`);
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 860,
    minWidth: 940,
    minHeight: 620,
    show: false,
    backgroundColor: "#0a100e",
    title: "CELL-ID AI",
    titleBarStyle: process.platform === "darwin" ? "hiddenInset" : "default",
    trafficLightPosition: { x: 16, y: 18 },
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      spellcheck: false,
    },
  });

  mainWindow.once("ready-to-show", () => {
    if (!SMOKE) mainWindow.show();
  });
  mainWindow.on("closed", () => { mainWindow = null; });

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//.test(url)) shell.openExternal(url);
    return { action: "deny" };
  });

  mainWindow.webContents.on("will-navigate", (event, url) => {
    if (!url.startsWith(`${SCHEME}://${HOST}/`)) {
      event.preventDefault();
      if (/^https?:\/\//.test(url)) shell.openExternal(url);
    }
  });

  mainWindow.loadURL(`${SCHEME}://${HOST}/index.html`);

  if (SMOKE) {
    mainWindow.webContents.once("did-finish-load", async () => {
      try {
        const result = await mainWindow.webContents.executeJavaScript(`
          new Promise((resolve) => {
            const started = Date.now();
            const check = () => {
              const h1 = document.querySelector("h1");
              if (h1 || Date.now() - started > 8000) {
                resolve({
                  title: document.title,
                  h1: h1 ? h1.textContent : null,
                  crumb: document.getElementById("crumb")?.textContent || null,
                  profiles: (JSON.parse(localStorage.getItem("cellid.pwa.v1") || "{}").profiles || []).length,
                  hash: location.hash,
                  version: document.getElementById("app-version")?.textContent || null,
                  theme: document.documentElement.dataset.theme || null,
                });
              } else {
                setTimeout(check, 100);
              }
            };
            check();
          })
        `);
        console.log("SMOKE_OK " + JSON.stringify(result));
      } catch (error) {
        console.error("SMOKE_FAIL", error);
      }
      setTimeout(() => app.quit(), 400);
    });
  }
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on("second-instance", () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    if (process.platform === "darwin" && fs.existsSync(DEV_ICON)) app.dock.setIcon(DEV_ICON);
    registerProtocol();
    if (!fs.existsSync(path.join(RENDERER, "index.html"))) {
      dialog.showErrorBox(
        "Fichiers manquants",
        "Le dossier renderer est absent. Lancez « npm run sync » avant de démarrer l'application."
      );
      app.quit();
      return;
    }
    createMenu();
    session.defaultSession.setPermissionRequestHandler((_wc, permission, callback) => {
      callback(permission === "clipboard-sanitized-write");
    });
    createWindow();

    app.on("activate", () => {
      if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
  });

  app.on("window-all-closed", () => {
    if (process.platform !== "darwin") app.quit();
  });
}
