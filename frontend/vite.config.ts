import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
export default defineConfig({
	plugins: [react(), tailwindcss()],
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
