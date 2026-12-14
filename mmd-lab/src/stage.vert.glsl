attribute vec3 position;
uniform mat4 worldViewProjection;
varying vec2 stagePosition;

void main() {
    stagePosition = position.xz;
    gl_Position = worldViewProjection * vec4(position, 1.0);
}
