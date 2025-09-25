module.exports = {
	apps: [
		{
			name: "whisperstt-api",
			script: ".venv/bin/python",
			args: "api_server.py",
			cwd: "/Users/noahhero/GitHub/WhisperSTT",
			instances: 1,
			exec_mode: "fork",
			env: {
				NODE_ENV: "production",
				PORT: 8000,
			},
			env_production: {
				NODE_ENV: "production",
				PORT: 8000,
			},
			log_file: "./logs/pm2.log",
			out_file: "./logs/pm2-out.log",
			error_file: "./logs/pm2-error.log",
			log_date_format: "YYYY-MM-DD HH:mm:ss Z",
			merge_logs: true,
			max_memory_restart: "1G",
			restart_delay: 4000,
			max_restarts: 10,
			min_uptime: "10s",
			watch: false,
			ignore_watch: ["node_modules", "logs", "uploads"],
			kill_timeout: 5000,
			wait_ready: true,
			listen_timeout: 10000,
		},
	],
};
