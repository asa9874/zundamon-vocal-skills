import { ArcRotateCamera } from "@babylonjs/core/Cameras/arcRotateCamera";
import { DirectionalLight } from "@babylonjs/core/Lights/directionalLight";
import { HemisphericLight } from "@babylonjs/core/Lights/hemisphericLight";
import { ShadowGenerator } from "@babylonjs/core/Lights/Shadows/shadowGenerator";
import "@babylonjs/core/Lights/Shadows/shadowGeneratorSceneComponent";
import { StandardMaterial } from "@babylonjs/core/Materials/standardMaterial";
import { Color3, Color4 } from "@babylonjs/core/Maths/math.color";
import { Vector3 } from "@babylonjs/core/Maths/math.vector";
import { CreateCylinder } from "@babylonjs/core/Meshes/Builders/cylinderBuilder";
import { CreateGround } from "@babylonjs/core/Meshes/Builders/groundBuilder";
import { CreateSphere } from "@babylonjs/core/Meshes/Builders/sphereBuilder";
import { CreateTorus } from "@babylonjs/core/Meshes/Builders/torusBuilder";
import { Scene } from "@babylonjs/core/scene";
import { gsap } from "gsap";

export function createZundamonStage(scene: Scene) {
  const cream = Color3.FromHexString("#f7f6e6");
  scene.clearColor = Color4.FromColor3(cream);
  scene.fogColor = cream;
  scene.fogMode = Scene.FOGMODE_LINEAR;
  scene.fogStart = 43;
  scene.fogEnd = 109;
  scene.ambientColor = new Color3(0.20, 0.23, 0.18);

  const camera = new ArcRotateCamera("Bean Step camera", -1.53, 1.40, 43.2, new Vector3(-5.9, 10.5, 0), scene);
  camera.fov = 0.59;
  camera.maxZ = 125;
  scene.activeCamera = camera;
  const cameraTrack = gsap.timeline({ paused: true })
    .to(camera, { alpha: -1.73, beta: 1.44, radius: 43.8, duration: 2.1, ease: "sine.inOut" })
    .to(camera, { alpha: -1.43, beta: 1.33, radius: 41.6, duration: 2.2, ease: "sine.inOut" })
    .to(camera, { alpha: -1.69, beta: 1.43, radius: 43.0, duration: 2.3, ease: "sine.inOut" })
    .to(camera, { alpha: -1.60, beta: 1.43, radius: 40.9, duration: 1.4, ease: "sine.out" });

  const fill = new HemisphericLight("Sky fill", new Vector3(0, 1, 0), scene);
  fill.intensity = 0.66;
  fill.diffuse = new Color3(0.96, 1, 0.90);
  fill.groundColor = new Color3(0.66, 0.74, 0.49);
  const key = new DirectionalLight("Soft key", new Vector3(0.35, -0.86, 0.53), scene);
  key.position.set(-12, 31, -21);
  key.intensity = 0.83;
  key.diffuse = new Color3(1, 0.97, 0.89);
  key.autoCalcShadowZBounds = true;
  const shadows = new ShadowGenerator(1536, key);
  shadows.usePercentageCloserFiltering = true;
  shadows.bias = 0.001;
  shadows.setDarkness(0.27);

  function material(name: string, hex: string, sheen = 0.08) {
    const value = new StandardMaterial(name, scene);
    value.diffuseColor = Color3.FromHexString(hex);
    value.specularColor = new Color3(sheen, sheen, sheen);
    return value;
  }

  const cyclorama = CreateGround("Cream cyclorama", { width: 190, height: 190 }, scene);
  cyclorama.position.y = -0.56;
  cyclorama.material = material("Ivory", "#dce3ca");
  cyclorama.receiveShadows = true;

  const riser = CreateCylinder("Rounded green stage", {
    diameterTop: 17.0, diameterBottom: 17.6, height: 0.54, tessellation: 96,
  }, scene);
  riser.position.set(0, -0.29, 0.9);
  riser.material = material("Pistachio stage", "#a2c780");
  riser.receiveShadows = true;

  const ringMaterial = material("Cream stage inlay", "#e1efb6", 0.18);
  for (const [diameter, thickness] of [[16.27, 0.07], [15.55, 0.045]]) {
    const ring = CreateTorus("Stage inlay", { diameter, thickness, tessellation: 112 }, scene);
    ring.position.set(0, 0.012, 0.9);
    ring.material = ringMaterial;
  }

  const green = material("Edamame", "#81ab55", 0.12);
  const yellow = material("Lemon", "#e7c567", 0.12);
  const white = material("Cream", "#e6e6cc", 0.085);
  const props = [
    { position: [10.7, 2.0, 5.2], scale: [1.52, 2.0, 1.22], angle: -0.52, material: green },
    { position: [13.2, 1.1, 3.1], scale: [1.12, 1.46, 0.80], angle: 0.70, material: yellow },
    { position: [8.9, 0.45, 8.3], scale: [0.69, 0.94, 0.68], angle: 0.54, material: white },
    { position: [-11.1, 0.43, 7], scale: [0.81, 1, 0.71], angle: -0.53, material: yellow },
  ];
  for (const prop of props) {
    const seed = CreateSphere("Studio bean", { diameter: 2, segments: 24 }, scene);
    seed.position.copyFrom(Vector3.FromArray(prop.position));
    seed.scaling.copyFrom(Vector3.FromArray(prop.scale));
    seed.rotation.z = prop.angle;
    seed.material = prop.material;
    shadows.addShadowCaster(seed);
  }
  return { camera, cameraTrack, shadows };
}
