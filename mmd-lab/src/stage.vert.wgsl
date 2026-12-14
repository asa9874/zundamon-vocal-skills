attribute position: vec3<f32>;
uniform worldViewProjection: mat4x4<f32>;
varying stagePosition: vec2<f32>;

@vertex
fn main(input: VertexInputs) -> FragmentInputs {
    vertexOutputs.stagePosition = vertexInputs.position.xz;
    vertexOutputs.position = uniforms.worldViewProjection * vec4<f32>(vertexInputs.position, 1.0);
}
