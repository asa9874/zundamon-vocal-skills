precision highp float;
uniform float time;
varying vec2 stagePosition;

void main() {
    float radius = length(stagePosition);
    vec2 cell = abs(fract(stagePosition + 0.5) - 0.5);
    float grid = 1.0 - smoothstep(0.014, 0.045, min(cell.x, cell.y));
    float halo = exp(-0.075 * radius * radius);
    float ring = 1.0 - smoothstep(0.016, 0.062, abs(radius - 2.05 - 0.16 * sin(time * 12.56637)));
    vec3 color = vec3(0.041, 0.070, 0.15) + vec3(0.045, 0.13, 0.19) * halo;
    color += vec3(0.12, 0.37, 0.48) * grid * halo * 0.65;
    color += vec3(0.12, 0.59, 0.65) * ring;
    gl_FragColor = vec4(color, 1.0);
}
