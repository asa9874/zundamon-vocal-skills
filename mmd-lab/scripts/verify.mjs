import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { access, copyFile, mkdir, mkdtemp, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { preview } from "vite";
import { danceDuration, duration, renderCommand } from "../src/command.ts";

const root = fileURLToPath(new URL("../", import.meta.url));
const output = path.join(root, "out");
const danceAssets = path.join(root, ".cache", "zundamon");
process.env.PLAYWRIGHT_BROWSERS_PATH ??= path.join(root, ".cache", "playwright");
const { chromium } = await import("playwright");
const [, , task, ...args] = process.argv;
const { values: flags } = parseArgs({
  args,
  options: {
    command: { type: "string" },
    backend: { type: "string" },
    software: { type: "boolean" },
    headed: { type: "boolean" },
  },
});

async function gpuReport(browser) {
  const cdp = await browser.newBrowserCDPSession();
  const { gpu } = await cdp.send("SystemInfo.getInfo");
  await cdp.detach();
  const page = await browser.newPage();
  try {
    await page.route("http://127.0.0.1/probe", route => route.fulfill({
      contentType: "text/html",
      body: "<!doctype html><title>Local GPU probe</title>",
    }));
    await page.goto("http://127.0.0.1/probe");
    const web = await page.evaluate(async () => {
      const gl = document.createElement("canvas").getContext("webgl2");
      const debug = gl?.getExtension("WEBGL_debug_renderer_info");
      const webgl2 = gl ? {
        vendor: gl.getParameter(debug?.UNMASKED_VENDOR_WEBGL ?? gl.VENDOR),
        renderer: gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER),
      } : null;
      let webgpu = null;
      let webgpuError = null;
      try {
        const adapter = await navigator.gpu?.requestAdapter();
        if (!adapter) throw new Error("No WebGPU adapter");
        const { vendor, architecture, device, description, isFallbackAdapter } = adapter.info;
        const gpuDevice = await adapter.requestDevice();
        webgpu = { vendor, architecture, device, description, isFallbackAdapter, deviceCreated: true };
        gpuDevice.destroy();
      } catch (error) {
        webgpuError = String(error);
      }
      return { secureContext: isSecureContext, webgl2, webgpu, webgpuError };
    });
    return {
      mode: flags.software ? "software" : "default",
      headed: Boolean(flags.headed),
      browser: browser.version(),
      web,
      chromium: {
        devices: gpu.devices,
        featureStatus: gpu.featureStatus,
        glRenderer: gpu.auxAttributes?.glRenderer,
      },
    };
  } finally {
    await page.close();
  }
}

async function openScene(browser, url, command, dance = false) {
  const page = await browser.newPage({
    viewport: { width: command.width, height: command.height },
    deviceScaleFactor: 1,
  });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("console", message => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.route("**/*", route => {
    const request = new URL(route.request().url());
    if (dance && request.origin === url.origin && request.pathname.startsWith("/zundamon-assets/")) {
      const asset = decodeURIComponent(request.pathname.slice("/zundamon-assets/".length));
      if (!/^(zundamon\.pmx|bean-step\.vmd|Textures\/(Character|Matcap|Toon)\/\[[A-Z]+\][\w-]+\.png)$/.test(asset)) {
        errors.push(`Unrecognized dance asset: ${asset}`);
        return route.abort();
      }
      return route.fulfill({
        path: path.join(danceAssets, asset),
        contentType: asset.endsWith(".png") ? "image/png" : "application/octet-stream",
      });
    }
    if (request.origin === url.origin || ["data:", "blob:"].includes(request.protocol)) return route.continue();
    errors.push(`External request: ${request.href}`);
    return route.abort();
  });
  await page.addInitScript(value => { window.mmdCommand = value; }, command);
  try {
    await page.goto(url.href);
    await page.waitForFunction(() => window.mmdReady || window.mmdError);
    const error = await page.evaluate(() => window.mmdError);
    assert.equal(error, undefined, error);
    assert.deepEqual(errors, []);
    return { page, errors };
  } catch (error) {
    await page.close();
    throw new Error([`Unable to start ${command.backend}`, ...errors].join("\n"), { cause: error });
  }
}

function ffmpeg(args, extra = {}) {
  return execFileSync("ffmpeg", ["-nostdin", "-hide_banner", "-loglevel", "error", ...args], extra);
}

async function verifyRender(browser, command, gpu, dance) {
  const seconds = dance ? danceDuration : duration;
  const audioPath = dance ? path.join(danceAssets, "bean-step.wav") : path.join(root, "dist", "fixtures", "pulse.wav");
  await access(dance ? path.join(danceAssets, "zundamon.pmx") : path.join(root, "dist", "fixtures", "orbit.pmx"));
  await access(audioPath);
  const prefix = dance ? `zundamon-${command.backend}` : command.backend;
  const folder = await mkdtemp(path.join(output, `${prefix}-`));
  const server = await preview({ root, preview: { host: "127.0.0.1", port: 0 } });
  const address = server.httpServer.address();
  assert(address && typeof address === "object", "Vite did not bind to loopback");
  const url = new URL(`http://127.0.0.1:${address.port}/`);
  if (dance) url.searchParams.set("demo", "zundamon");
  try {
    const { page, errors } = await openScene(browser, url, command, dance);
    const info = await page.evaluate(() => window.mmdReady.modelInfo);
    if (dance) {
      assert(info.bones.includes("センター") && info.bones.includes("右足ＩＫ"));
      assert(info.materials.includes("[FACE]Face"));
      assert.equal(info.motionEndFrame, 30 * seconds);
      assert.equal(info.rigidBodies, 49);
      assert.equal(info.joints, 35);
    } else {
      assert.deepEqual(info, {
        bones: ["Root", "Arm", "Antenna"], materials: ["Ceramic", "Graphite", "Amber"],
        rigidBodies: 2, joints: 1, motionEndFrame: 120,
      });
    }

    const frameCount = seconds * command.fps;
    const probeFrames = (dance ? [0, 0.5, 1, 4, 6, 7.5] : [0, 0.5, 1, 1.5]).map(time => time * command.fps);
    const samples = [];
    const rootXByFrame = [];
    let firstImage;
    for (let frame = 0; frame < frameCount; frame += 1) {
      const state = await page.evaluate(index => window.mmdReady.renderFrame(index), frame);
      assert(state.shaderReady, `Shader stopped being ready at frame ${frame}`);
      assert(Number.isFinite(state.rootX) && state.sampleMatrix.every(Number.isFinite), "Invalid bone transform");
      rootXByFrame.push(state.rootX);
      const image = await page.screenshot({ path: path.join(folder, `frame-${String(frame).padStart(4, "0")}.png`) });
      if (frame === 0) firstImage = image;
      if (frame === probeFrames[1]) assert(!image.equals(firstImage), "Captured frames are identical");
      if (probeFrames.includes(frame)) samples.push(state);
    }
    assert.deepEqual(errors, []);
    await page.close();
    assert(Math.abs(samples[0].rootX) < 0.01);
    if (dance) {
      assert(Math.max(...rootXByFrame) - Math.min(...rootXByFrame) > 0.9, "The dance step did not move the center");
      assert(Math.abs(samples[1].sampleMatrix[13] - samples[0].sampleMatrix[13]) > 1, "The wrist did not rise in the wave");
    } else {
      assert(Math.abs(samples[1].rootX - 0.68) < 0.03, "VMD frame 15 did not move Root to x=0.68");
    }
    assert(Math.abs(samples.at(-1).cameraAlpha - samples[0].cameraAlpha) > 0.02, "GSAP did not move the camera");

    let physicsDelta = null;
    if (command.physics && !dance) {
      const control = await openScene(browser, url, { ...command, physics: false });
      const differences = [];
      for (const [index, frame] of probeFrames.entries()) {
        const withoutPhysics = await control.page.evaluate(value => window.mmdReady.renderFrame(value), frame);
        assert(Math.abs(withoutPhysics.rootX - samples[index].rootX) < 0.01, "Physics control changed the VMD Root track");
        differences.push(...withoutPhysics.sampleMatrix.map((value, i) => Math.abs(value - samples[index].sampleMatrix[i])));
      }
      assert.deepEqual(control.errors, []);
      await control.page.close();
      physicsDelta = Math.max(...differences);
      assert(physicsDelta > 0.05, "Bullet did not affect the jointed Antenna bone");
    }

    const colors = ffmpeg(["-i", path.join(folder, "frame-0000.png"), "-vf", "scale=32:18",
      "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]);
    const distinctColors = new Set();
    let amberPixels = 0;
    for (let i = 0; i < colors.length; i += 3) {
      distinctColors.add(colors.readUIntBE(i, 3));
      const [red, green, blue] = colors.subarray(i, i + 3);
      if (red > green && green > blue + 12) amberPixels += 1;
    }
    assert(distinctColors.size > 20, "Capture appears blank");
    if (!dance) assert(amberPixels > 0, "The gold PMX material is missing from the capture");

    const movie = path.join(folder, dance ? "zundamon-bean-step.mp4" : "orbit.mp4");
    const metadata = dance ? [
      "-metadata", "title=Zundamon / Bean Step",
      "-metadata", "comment=Fan animation. 3D model by QUAPPA-EL. Zundamon character by SSS LLC.",
    ] : [];
    ffmpeg(["-framerate", String(command.fps), "-i", path.join(folder, "frame-%04d.png"),
      "-i", audioPath, "-map", "0:v:0", "-map", "1:a:0",
      "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
      "-t", String(seconds), ...metadata, "-movflags", "+faststart", movie], { stdio: "inherit" });
    const media = JSON.parse(execFileSync("ffprobe", [
      "-v", "error", "-show_streams", "-show_format", "-of", "json", movie,
    ], { encoding: "utf8" }));
    const video = media.streams.find(stream => stream.codec_type === "video");
    const audio = media.streams.find(stream => stream.codec_type === "audio");
    assert.equal(video?.codec_name, "h264");
    assert.equal(audio?.codec_name, "aac");
    assert.deepEqual([video.width, video.height], [command.width, command.height]);
    assert.equal(Number(video.nb_frames), frameCount);
    assert.equal(video.avg_frame_rate, `${command.fps}/1`);
    for (const reported of [video.duration, audio.duration, media.format.duration]) {
      assert(Math.abs(Number(reported) - seconds) < 0.05, "MP4 duration mismatch");
    }
    ffmpeg(["-xerror", "-i", movie, "-f", "null", "-"], { stdio: "inherit" });
    if (dance) await copyFile(path.join(danceAssets, "bean-step.vmd"), path.join(folder, "bean-step.vmd"));

    await writeFile(path.join(folder, "report.json"), JSON.stringify({
      command, gpu, model: info, samples, rootXByFrame, physicsDelta,
      distinctColors: distinctColors.size, amberPixels, media,
    }, null, 2) + "\n");
    console.log(`Verified ${frameCount} ${command.backend} frames, H.264 + AAC: ${movie}`);
  } finally {
    await server.close();
  }
}

assert(["probe", "render", "dance"].includes(task), "Expected probe, render or dance");
await mkdir(output, { recursive: true });
const dance = task === "dance";
const defaultCommand = dance && !flags.command
  ? { backend: "webgl", width: 1280, height: 720, fps: 30, physics: true }
  : task === "probe" ? null
  : JSON.parse(await readFile(flags.command ?? path.join(root, "render.example.json"), "utf8"));
const command = defaultCommand ? renderCommand.parse({
  ...defaultCommand,
  ...(flags.backend === undefined ? {} : { backend: flags.backend }),
}) : null;
const browser = await chromium.launch({
  channel: "chromium",
  headless: !flags.headed,
  args: flags.software
    ? ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--enable-unsafe-webgpu", "--use-webgpu-adapter=swiftshader"]
    : [],
});
try {
  const gpu = await gpuReport(browser);
  if (command) await verifyRender(browser, command, gpu, dance);
  else {
    const dest = path.join(output, `gpu-${gpu.mode}${flags.headed ? "-headed" : ""}.json`);
    await writeFile(dest, JSON.stringify(gpu, null, 2) + "\n");
    console.log(JSON.stringify(gpu.web, null, 2));
    console.log(dest);
  }
} finally {
  await browser.close();
}
