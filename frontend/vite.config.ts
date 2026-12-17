import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
export default defineConfig({
	plugins: [react(), tailwindcss()],
	build: {
		rolldownOptions: {
			output: {
				codeSplitting: {
					groups: [
						{
							name: "highlight",
							test: /node_modules[\\/]((lowlight|highlight\.js|rehype-highlight)[\\/])/,
						},
					],
				},
			},
		},
	},
	server: {
		host: "127.0.0.1",
		port: 5173,
		strictPort: true,
		proxy: {
			"/api":
				process.env.DM_TEST_API === "1"
					? "http://127.0.0.1:18080"
					: "http://127.0.0.1:8000",
		},
	},
});
