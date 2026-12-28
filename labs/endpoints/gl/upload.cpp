// OpenGL ES 3.0 pbuffer. Run with EGL_PLATFORM=surfaceless on Linux Mesa.
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>

void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}
struct Offscreen {
    EGLDisplay display = EGL_NO_DISPLAY;
    EGLSurface surface = EGL_NO_SURFACE;
    EGLContext context = EGL_NO_CONTEXT;
    Offscreen() = default;
    Offscreen(const Offscreen&) = delete;
    void init() {
        display = eglGetDisplay(EGL_DEFAULT_DISPLAY);
        require(display != EGL_NO_DISPLAY && eglInitialize(display, nullptr, nullptr),
                "need headless EGL and Mesa");
        require(eglBindAPI(EGL_OPENGL_ES_API), "bind ES");
        const EGLint attrs[] = {
            EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT_KHR,
            EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8, EGL_NONE};
        EGLint count = 0;
        EGLConfig config = {};
        require(eglChooseConfig(display, attrs, &config, 1, &count) && count == 1, "need GLES3 pbuffer");
        const EGLint size[] = {EGL_WIDTH, 3, EGL_HEIGHT, 2, EGL_NONE};
        surface = eglCreatePbufferSurface(display, config, size);
        require(surface != EGL_NO_SURFACE, "pbuffer");
        const EGLint version[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE};
        context = eglCreateContext(display, config, EGL_NO_CONTEXT, version);
        require(context != EGL_NO_CONTEXT && eglMakeCurrent(display, surface, surface, context),
                "make current");
    }
    ~Offscreen() {
        if (display == EGL_NO_DISPLAY) return;
        eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
        if (context != EGL_NO_CONTEXT) eglDestroyContext(display, context);
        if (surface != EGL_NO_SURFACE) eglDestroySurface(display, surface);
        eglTerminate(display);
    }
};
GLuint shader(GLenum type, const char* source) {
    GLuint id = glCreateShader(type);
    glShaderSource(id, 1, &source, nullptr);
    glCompileShader(id);
    GLint ok = GL_FALSE;
    glGetShaderiv(id, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char message[1024]{};
        glGetShaderInfoLog(id, sizeof message, nullptr, message);
        glDeleteShader(id);
        throw std::runtime_error(message);
    }
    return id;
}
int run(const std::string& mode) {
    Offscreen output;
    output.init();
    std::cout << "GL " << glGetString(GL_VERSION) << ", " << glGetString(GL_RENDERER) << '\n';
    GLuint program = glCreateProgram();
    const auto v = shader(GL_VERTEX_SHADER, R"(#version 300 es
void main() {
    vec2 corner[3] = vec2[3](vec2(-1,-1), vec2(3,-1), vec2(-1,3));
    gl_Position = vec4(corner[gl_VertexID],0,1);
})");
    const auto f = shader(GL_FRAGMENT_SHADER, R"(#version 300 es
precision highp float;
uniform highp sampler2D plane;
uniform int flip;
out vec4 pixel;
void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    if (flip == 1) p.y = 1 - p.y;
    float level = texelFetch(plane,p,0).r;
    pixel = vec4(level,level,level,1);
})");
    for (GLuint id : {v, f}) { glAttachShader(program, id); glDeleteShader(id); }
    glLinkProgram(program);
    GLint linked = GL_FALSE;
    glGetProgramiv(program, GL_LINK_STATUS, &linked);
    if (!linked) {
        char message[1024]{};
        glGetProgramInfoLog(program, sizeof message, nullptr, message);
        throw std::runtime_error(message);
    }

    // The two sentinel bytes are deliberately allocated for the bad alignment test.
    const std::array<GLubyte, 8> image{10,20,30,130,140,150,240,0};
    GLuint texture = 0;
    glGenTextures(1, &texture);
    glBindTexture(GL_TEXTURE_2D, texture);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glPixelStorei(GL_UNPACK_ALIGNMENT, mode == "pad" ? 4 : 1);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 3, 2, 0, GL_RED, GL_UNSIGNED_BYTE, image.data());
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
    require(glGetError() == GL_NO_ERROR, "upload failed");

    glUseProgram(program);
    glUniform1i(glGetUniformLocation(program, "plane"), 0);
    glUniform1i(glGetUniformLocation(program, "flip"), mode == "invert" ? 0 : 1);
    glDisable(GL_DITHER);
    glViewport(0, 0, 3, 2);
    glDrawArrays(GL_TRIANGLES, 0, 3);
    std::array<GLubyte, 24> result{};
    glReadPixels(0, 0, 3, 2, GL_RGBA, GL_UNSIGNED_BYTE, result.data());
    require(glGetError() == GL_NO_ERROR, "draw or read failed");
    int wrong = 0;
    for (int y = 0; y < 2; ++y) {
        std::cout << (y == 0 ? "top" : "bottom");
        for (int x = 0; x < 3; ++x) {
            const int offset = ((1 - y) * 3 + x) * 4;
            const int expected = image[y * 3 + x];
            std::cout << ' ' << static_cast<int>(result[offset]);
            bool bad = false;
            for (int j = 0; j < 3; ++j)
                bad |= std::abs(result[offset + j] - expected) > 1;
            wrong += bad;
        }
        std::cout << '\n';
    }
    glDeleteTextures(1, &texture);
    glUseProgram(0);
    glDeleteProgram(program);
    std::cout << (wrong ? "FAIL" : "PASS") << " mismatched_pixels=" << wrong << '\n';
    return wrong ? 1 : 0;
}
int main(int argc, char** argv) {
    try {
        const std::string mode = argc == 1 ? "safe" : argv[1];
        if (mode != "safe" && mode != "pad" && mode != "invert") {
            std::cerr << "usage: upload [safe|pad|invert]\n";
            return 2;
        }
        return run(mode);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 3;
    }
}
