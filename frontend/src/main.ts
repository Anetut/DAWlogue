import "./styles/main.css";
import { backend } from "./api/backend";
import { createElement } from "./dom";

async function renderApp(container: HTMLElement): Promise<void> {
  const appInfo = await backend.getAppInfo();
  container.replaceChildren(
    createElement("header", { className: "app-header" }, [
      createElement("h1", { text: appInfo.name }),
      createElement("span", { className: "app-version", text: `v${appInfo.version}` }),
    ]),
    createElement("main", { className: "empty-state" }, [
      createElement("p", { text: "Open an Ableton project folder to get started." }),
    ]),
  );
}

const appContainer = document.querySelector<HTMLElement>("#app");
if (!appContainer) throw new Error("Missing #app container in index.html");
void renderApp(appContainer);
