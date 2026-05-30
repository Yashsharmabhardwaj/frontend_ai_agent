"""Framework router — selects scaffold hints per framework choice."""

FRAMEWORK_SCAFFOLDS = {
    "react": {
        "boilerplate_hint": "Use functional components with hooks. Use Vite as build tool with @vitejs/plugin-react. Import React and ReactDOM.",
        "file_extension": ".jsx",
        "imports": ["react", "react-dom"],
        "output_type": "component",
    },
    "vue": {
        "boilerplate_hint": "Use Vue 3 Composition API with <script setup>. Single File Component format.",
        "file_extension": ".vue",
        "imports": ["vue"],
        "output_type": "sfc",
    },
    "angular": {
        "boilerplate_hint": "Use Angular standalone components with signals. TypeScript required.",
        "file_extension": ".ts",
        "imports": ["@angular/core", "@angular/common"],
        "output_type": "component",
    },
    "nextjs": {
        "boilerplate_hint": "Use Next.js 14 App Router. 'use client' directive for interactive components. Server components by default.",
        "file_extension": ".tsx",
        "imports": ["next", "react"],
        "output_type": "page",
    },
    "threejs": {
        "boilerplate_hint": "Use Three.js with ES modules. Include scene, camera, renderer setup. Handle resize and dispose.",
        "file_extension": ".js",
        "imports": ["three"],
        "output_type": "module",
    },
    "webgl": {
        "boilerplate_hint": "Raw WebGL with custom shaders. Include vertex and fragment shaders inline. Handle canvas resize.",
        "file_extension": ".html",
        "imports": [],
        "output_type": "single_file",
    },
    "gsap": {
        "boilerplate_hint": "Use GSAP with ScrollTrigger. Register plugins before use. Use gsap.context() for cleanup.",
        "file_extension": ".js",
        "imports": ["gsap", "gsap/ScrollTrigger"],
        "output_type": "module",
    },
    "vanilla": {
        "boilerplate_hint": "Single HTML file with inline CSS and JavaScript. No build tools required.",
        "file_extension": ".html",
        "imports": [],
        "output_type": "single_file",
    },
}


class FrameworkRouter:
    """Select scaffold configuration per framework."""

    def get_scaffold(self, framework: str) -> dict:
        """Return scaffold hints for the given framework.

        Args:
            framework: Framework identifier string.

        Returns:
            Dict with boilerplate_hint, file_extension, imports, output_type.
        """
        return FRAMEWORK_SCAFFOLDS.get(
            framework,
            FRAMEWORK_SCAFFOLDS["vanilla"],
        )

    def get_output_instruction(self, framework: str) -> str:
        """Generate output format instruction for the prompt."""
        scaffold = self.get_scaffold(framework)
        output_type = scaffold["output_type"]

        if output_type == "single_file":
            return (
                "Output a single, complete HTML file with all CSS in a <style> tag "
                "and all JavaScript in a <script> tag. The file must be immediately "
                "runnable by opening in a browser. Use the format:\n"
                "```html\n<complete file>\n```"
            )
        elif output_type == "sfc":
            return (
                "Output a production-grade Vue 3 project structure with multiple files. "
                "Use the multi-file format:\n"
                "// FILE: src/App.vue\n"
                "// FILE: src/components/ComponentName.vue\n"
                "// FILE: src/composables/useHook.ts\n"
                "// FILE: src/styles/main.css\n"
                "// FILE: package.json\n"
                "Include <script setup lang=\"ts\">, <style scoped>, proper composables, "
                "and a package.json with all dependencies."
            )
        elif output_type == "page":
            return (
                "Output a production-grade Next.js 14 App Router project structure. "
                "Use the multi-file format:\n"
                "// FILE: app/page.tsx\n"
                "// FILE: app/layout.tsx\n"
                "// FILE: components/ComponentName.tsx\n"
                "// FILE: hooks/useHook.ts\n"
                "// FILE: lib/utils.ts\n"
                "// FILE: styles/globals.css\n"
                "// FILE: package.json\n"
                "// FILE: tailwind.config.ts\n"
                "Use 'use client' directive for interactive components. "
                "Separate server and client components. Include TypeScript types. "
                "Use Tailwind CSS for styling. Include package.json with all deps."
            )
        elif output_type == "component" and framework == "react":
            return (
                "Output a production-grade React project structure. "
                "Use the multi-file format:\n"
                "// FILE: src/App.tsx\n"
                "// FILE: src/components/ComponentName.tsx\n"
                "// FILE: src/hooks/useHook.ts\n"
                "// FILE: src/utils/helpers.ts\n"
                "// FILE: src/styles/globals.css\n"
                "// FILE: src/types/index.ts\n"
                "// FILE: package.json\n"
                "Use functional components with hooks. Separate concerns properly. "
                "Include TypeScript types. Include package.json with all dependencies."
            )
        elif output_type == "component" and framework == "angular":
            return (
                "Output a production-grade Angular standalone component project. "
                "Use the multi-file format:\n"
                "// FILE: src/app/app.component.ts\n"
                "// FILE: src/app/app.component.html\n"
                "// FILE: src/app/app.component.css\n"
                "// FILE: src/app/components/feature.component.ts\n"
                "// FILE: src/app/services/data.service.ts\n"
                "// FILE: package.json\n"
                "Use standalone components with signals. Include proper services and types."
            )
        elif output_type == "module" and framework == "threejs":
            return (
                "Output a production-grade Three.js project structure. "
                "Use the multi-file format:\n"
                "// FILE: src/main.ts\n"
                "// FILE: src/scene/SceneManager.ts\n"
                "// FILE: src/scene/objects/Particles.ts\n"
                "// FILE: src/shaders/vertex.glsl\n"
                "// FILE: src/shaders/fragment.glsl\n"
                "// FILE: src/utils/math.ts\n"
                "// FILE: index.html\n"
                "// FILE: package.json\n"
                "Separate scene management, objects, shaders, and utilities. "
                "Include proper dispose patterns and resize handlers in each class."
            )
        else:
            return (
                "Output a complete, runnable project with multiple files. "
                "Use the multi-file format: // FILE: path/to/file.ext\n"
                "Separate concerns into logical files. Include package.json."
            )
