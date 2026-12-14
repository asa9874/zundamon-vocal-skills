import { z } from "zod";

const evenDimension = z.number().int().min(16).max(3840).multipleOf(2);

export const renderCommand = z.strictObject({
  backend: z.enum(["webgl", "webgpu"]),
  width: evenDimension,
  height: evenDimension,
  fps: z.union([z.literal(24), z.literal(30), z.literal(60)]),
  physics: z.boolean(),
});

export type RenderCommand = z.infer<typeof renderCommand>;

export const previewCommand: RenderCommand = {
  backend: "webgl",
  width: 640,
  height: 360,
  fps: 30,
  physics: true,
};

export const duration = 4;
export const danceDuration = 8;
