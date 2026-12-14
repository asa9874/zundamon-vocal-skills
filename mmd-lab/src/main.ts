import { danceDuration, duration, previewCommand, renderCommand } from "./command";
import { createDemo } from "./scene";
import "./zundamon.css";

declare global {
  interface Window {
    mmdCommand?: unknown;
    mmdReady?: Awaited<ReturnType<typeof createDemo>>;
    mmdError?: string;
  }
}

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const status = document.querySelector<HTMLParagraphElement>("#status")!;
const play = document.querySelector<HTMLButtonElement>("#play")!;
const capture = window.mmdCommand !== undefined;
const params = new URLSearchParams(location.search);
const dance = capture && params.get("demo") === "zundamon";

function showError(error: unknown) {
  const message = error instanceof Error ? error.message : String(error);
  window.mmdError = message;
  status.hidden = false;
  status.textContent = message;
}

async function start() {
  const command = renderCommand.parse(window.mmdCommand ?? {
    ...previewCommand,
    backend: params.get("backend") ?? previewCommand.backend,
  });
  const demo = await createDemo(canvas, command, capture, dance);
  demo.renderFrame(0);
  status.hidden = true;
  if (dance) document.querySelector<HTMLElement>("#dance-titles")!.hidden = false;
  window.mmdReady = demo;
  if (capture) return;

  play.hidden = false;
  play.addEventListener("click", async () => {
    play.disabled = true;
    try {
      await demo.reset();
      const startTime = performance.now();
      const lastFrame = (dance ? danceDuration : duration) * command.fps - 1;
      let previousFrame = -1;
      const draw = (now: number) => {
        try {
          const frame = Math.min(lastFrame, Math.floor((now - startTime) * command.fps / 1000));
          if (frame !== previousFrame) demo.renderFrame(frame);
          previousFrame = frame;
          if (frame < lastFrame) requestAnimationFrame(draw);
          else play.disabled = false;
        } catch (error) {
          showError(error);
          play.disabled = false;
        }
      };
      requestAnimationFrame(draw);
    } catch (error) {
      showError(error);
      play.disabled = false;
    }
  });
}

start().catch(showError);
