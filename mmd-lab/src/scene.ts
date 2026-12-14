import { ArcRotateCamera } from "@babylonjs/core/Cameras/arcRotateCamera";
import { Engine } from "@babylonjs/core/Engines/engine";
import { WebGPUEngine } from "@babylonjs/core/Engines/webgpuEngine";
import { DirectionalLight } from "@babylonjs/core/Lights/directionalLight";
import { HemisphericLight } from "@babylonjs/core/Lights/hemisphericLight";
import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import { ShaderLanguage } from "@babylonjs/core/Materials/shaderLanguage";
import { ShaderMaterial } from "@babylonjs/core/Materials/shaderMaterial";
import "@babylonjs/core/Materials/standardMaterial";
import { Color4 } from "@babylonjs/core/Maths/math.color";
import { Matrix, Vector3 } from "@babylonjs/core/Maths/math.vector";
import { CreateGround } from "@babylonjs/core/Meshes/Builders/groundBuilder";
import { Mesh } from "@babylonjs/core/Meshes/mesh";
import { Scene } from "@babylonjs/core/scene";
import { MmdStandardMaterialBuilder } from "babylon-mmd/esm/Loader/mmdStandardMaterialBuilder";
import "babylon-mmd/esm/Loader/mmdOutlineRenderer";
import { MmdStandardMaterial } from "babylon-mmd/esm/Loader/mmdStandardMaterial.pure";
import { RegisterPmxLoader } from "babylon-mmd/esm/Loader/pmxLoader.pure";
import { VmdLoader } from "babylon-mmd/esm/Loader/vmdLoader";
import { MmdMesh } from "babylon-mmd/esm/Runtime/mmdMesh";
import { MmdWasmAnimation } from "babylon-mmd/esm/Runtime/Optimized/Animation/mmdWasmAnimation";
import { RegisterMmdWasmRuntimeModelAnimation } from "babylon-mmd/esm/Runtime/Optimized/Animation/mmdWasmRuntimeModelAnimation.pure";
import { MmdWasmInstanceTypeSPR } from "babylon-mmd/esm/Runtime/Optimized/InstanceType/singlePhysicsRelease";
import { GetMmdWasmInstance } from "babylon-mmd/esm/Runtime/Optimized/mmdWasmInstance";
import { MmdWasmRuntime } from "babylon-mmd/esm/Runtime/Optimized/mmdWasmRuntime";
import { MmdWasmPhysics } from "babylon-mmd/esm/Runtime/Optimized/Physics/mmdWasmPhysics";
import { gsap } from "gsap";
import { danceDuration, duration, type RenderCommand } from "./command";
import { createZundamonStage } from "./zundamon-stage";
import glslFragment from "./stage.frag.glsl?raw";
import glslVertex from "./stage.vert.glsl?raw";
import wgslFragment from "./stage.frag.wgsl?raw";
import wgslVertex from "./stage.vert.wgsl?raw";

RegisterPmxLoader();
RegisterMmdWasmRuntimeModelAnimation();

const tickRate = 120;

class FixedPhysics extends MmdWasmPhysics {
  override createPhysicsClock() {
    return { getDeltaTime: () => 1 / tickRate };
  }
}

function createOrbitStage(scene: Scene, webgpu: boolean) {
  scene.clearColor = new Color4(0.041, 0.070, 0.15, 1);
  const camera = new ArcRotateCamera("Camera", -1.25, 1.34, 11.8, new Vector3(0, 2.05, 0), scene);
  scene.activeCamera = camera;
  camera.fov = 0.53;
  const cameraTrack = gsap.timeline({ paused: true })
    .to(camera, { alpha: -1.81, beta: 1.43, radius: 10.5, duration: 2, ease: "sine.inOut" })
    .to(camera, { alpha: -1.30, beta: 1.33, radius: 11.7, duration: 2, ease: "sine.inOut" });

  const ambient = new HemisphericLight("Fill", new Vector3(0, 1, 0), scene);
  ambient.intensity = 0.58;
  const key = new DirectionalLight("Key", new Vector3(0.40, -0.95, 0.55), scene);
  key.intensity = 0.92;

  const ground = CreateGround("Stage", { width: 70, height: 70 }, scene);
  const shader = new ShaderMaterial("Pulse grid", scene, {
    vertexSource: webgpu ? wgslVertex : glslVertex,
    fragmentSource: webgpu ? wgslFragment : glslFragment,
  }, {
    attributes: ["position"],
    uniforms: ["worldViewProjection", "time"],
    shaderLanguage: webgpu ? ShaderLanguage.WGSL : ShaderLanguage.GLSL,
  });
  shader.setFloat("time", 0);
  ground.material = shader;
  return { camera, cameraTrack, shader, ground };
}

export async function createDemo(canvas: HTMLCanvasElement, command: RenderCommand, capture: boolean, dance = false) {
  const webgpu = command.backend === "webgpu";
  const options = { antialias: true, preserveDrawingBuffer: true };
  const engine = webgpu
    ? new WebGPUEngine(canvas, options)
    : new Engine(canvas, true, options, false);
  if (engine instanceof WebGPUEngine) await engine.initAsync();
  if (engine instanceof Engine && engine.webGLVersion !== 2) throw new Error("WebGL 2 is required");
  if (capture) engine.setSize(command.width, command.height);
  else {
    engine.resize();
    window.addEventListener("resize", () => engine.resize());
  }

  const scene = new Scene(engine);
  const orbitStage = dance ? null : createOrbitStage(scene, webgpu);
  const danceStage = dance ? createZundamonStage(scene) : null;
  const stage = orbitStage ?? danceStage!;
  const base = import.meta.env.BASE_URL;
  const modelPath = dance ? "zundamon-assets/zundamon.pmx" : "fixtures/orbit.pmx";
  const motionPath = dance ? "zundamon-assets/bean-step.vmd" : "fixtures/orbit.vmd";
  const [assets, motion, wasm] = await Promise.all([
    LoadAssetContainerAsync(base + modelPath, scene, {
      pluginOptions: { mmdmodel: { materialBuilder: new MmdStandardMaterialBuilder(), loggingEnabled: true } },
    }),
    new VmdLoader(scene).loadAsync(dance ? "Bean Step" : "Orbit", base + motionPath),
    GetMmdWasmInstance(new MmdWasmInstanceTypeSPR()),
  ]);
  assets.addAllToScene();
  const mesh = assets.meshes.find(mesh => mesh instanceof Mesh && MmdMesh.isMmdSkinnedMesh(mesh));
  if (!mesh || !MmdMesh.isMmdSkinnedMesh(mesh)) throw new Error("PMX loaded without an MMD skeleton");
  const outlinedSubMeshes = dance ? mesh.metadata.meshes.flatMap(part => part.subMeshes.filter(subMesh => {
    const material = subMesh.getMaterial();
    return material instanceof MmdStandardMaterial && material.renderOutline;
  })) : [];
  if (danceStage) {
    for (const part of mesh.metadata.meshes) danceStage.shadows.addShadowCaster(part);
  }
  const modelInfo = {
    bones: mesh.metadata.skeleton.bones.map(bone => bone.name),
    materials: mesh.metadata.materials.map(material => material.name),
    rigidBodies: mesh.metadata.rigidBodies.length,
    joints: mesh.metadata.joints.length,
    motionEndFrame: motion.endFrame,
  };
  const runtime = new MmdWasmRuntime(wasm, scene, command.physics ? new FixedPhysics(scene) : null);
  runtime.loggingEnabled = true;
  runtime.autoPhysicsInitialization = false;
  if (runtime.physics) {
    runtime.physics.fixedTimeStep = 1 / tickRate;
    runtime.physics.maxSubSteps = 1;
    runtime.physics.setGravity(new Vector3(0, dance ? -98 : -9.8, 0));
  }
  const model = runtime.createMmdModel(mesh, { buildPhysics: command.physics });
  const animation = new MmdWasmAnimation(motion, wasm, scene);
  model.setRuntimeAnimation(model.createRuntimeAnimation(animation));
  const rootBone = model.runtimeBones[modelInfo.bones.indexOf(dance ? "センター" : "Root")];
  const sampleBone = model.runtimeBones[modelInfo.bones.indexOf(dance ? "右手首" : "Antenna")];
  if (!rootBone || !sampleBone) throw new Error("Expected motion bones are missing from the model");

  const step = () => {
    runtime.beforePhysics(1000 / tickRate);
    runtime.afterPhysics();
  };
  let tick = 0;
  async function reset() {
    tick = 0;
    runtime.pauseAnimation();
    await runtime.seekAnimation(0, true);
    runtime.initializeMmdModelPhysics(model);
    step();
    if (dance && command.physics) {
      for (let settle = 0; settle < tickRate / 2; settle += 1) step();
    }
    await runtime.playAnimation();
  }
  await reset();

  const matrix = new Matrix();
  const translation = new Vector3();
  function renderFrame(frame: number) {
    if (!Number.isInteger(frame) || frame < 0 || frame >= (dance ? danceDuration : duration) * command.fps) {
      throw new Error(`Frame index out of range: ${frame}`);
    }
    const wantedTick = frame * tickRate / command.fps;
    if (wantedTick < tick) throw new Error("Call reset before stepping backwards");
    while (tick < wantedTick) {
      step();
      tick += 1;
    }
    const seconds = frame / command.fps;
    stage.cameraTrack.time(seconds);
    orbitStage?.shader.setFloat("time", seconds);
    engine.beginFrame();
    scene.render();
    engine.endFrame();

    return {
      rootX: rootBone.getWorldTranslationToRef(translation).x,
      sampleMatrix: Array.from(sampleBone.getWorldMatrixToRef(matrix).m),
      cameraAlpha: stage.camera.alpha,
      shaderReady: orbitStage?.shader.isReady(orbitStage.ground) ?? true,
    };
  }

  await scene.whenReadyAsync();
  if (outlinedSubMeshes.length > 0) {
    const renderer = scene.getMmdOutlineRenderer();
    const deadline = performance.now() + 15000;
    while (outlinedSubMeshes.map(subMesh => renderer.isReady(subMesh, false)).includes(false)) {
      if (performance.now() > deadline) throw new Error("MMD outline shader compilation timed out");
      await new Promise<void>(resolve => requestAnimationFrame(() => resolve()));
    }
  }
  return { modelInfo, renderFrame, reset };
}
