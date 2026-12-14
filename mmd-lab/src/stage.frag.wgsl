uniform time: f32;
varying stagePosition: vec2<f32>;

@fragment
fn main(input: FragmentInputs) -> FragmentOutputs {
    let point = fragmentInputs.stagePosition;
    let radius = length(point);
    let cell = abs(fract(point + 0.5) - 0.5);
    let grid = 1.0 - smoothstep(0.014, 0.045, min(cell.x, cell.y));
    let halo = exp(-0.075 * radius * radius);
    let ring = 1.0 - smoothstep(0.016, 0.062, abs(radius - 2.05 - 0.16 * sin(uniforms.time * 12.56637)));
    var color = vec3<f32>(0.041, 0.070, 0.15) + vec3<f32>(0.045, 0.13, 0.19) * halo;
    color += vec3<f32>(0.12, 0.37, 0.48) * grid * halo * 0.65;
    color += vec3<f32>(0.12, 0.59, 0.65) * ring;
    fragmentOutputs.color = vec4<f32>(color, 1.0);
}
