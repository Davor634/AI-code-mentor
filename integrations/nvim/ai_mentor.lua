-- =================================================================
-- ⚙️ CONFIGURATION: Set this to where you cloned AI-code-mentor!
-- =================================================================
local MENTOR_PATH = vim.fn.expand("~/path/to/AI-code-mentor/main.py")

-- ==========================================
-- AI MENTOR KEYMAPS & LOGIC
-- ==========================================

_G.run_mentor = function(args, needs_file)
	local cmd = { "python3", MENTOR_PATH, args }

	if needs_file then
		local current_file = vim.fn.expand("%:p")
		if current_file ~= "" then
			table.insert(cmd, current_file)
		end
	end

	local current_win = vim.api.nvim_get_current_win()

	-- Open a vertical split on the right (take up 40% of the screen)
	vim.cmd("vsplit")
	vim.cmd("vertical resize " .. math.floor(vim.o.columns * 0.4))
	local new_win = vim.api.nvim_get_current_win()

	local buf = vim.api.nvim_create_buf(false, true)
	vim.api.nvim_buf_set_option(buf, "buftype", "nofile")
	vim.api.nvim_buf_set_option(buf, "filetype", "markdown")
	vim.api.nvim_win_set_buf(new_win, buf)

	-- FIX FOR SCROLLING: Tell the window to wrap lines cleanly at word boundaries
	vim.wo[new_win].wrap = true
	vim.wo[new_win].linebreak = true
	vim.wo[new_win].breakindent = true

	vim.api.nvim_buf_set_lines(buf, 0, -1, false, { "# 🧠 Mentor is thinking..." })
	vim.api.nvim_set_current_win(current_win)

	local output = {}
	vim.fn.jobstart(cmd, {
		on_stdout = function(_, data)
			if data then
				for _, line in ipairs(data) do
					table.insert(output, line)
				end
				vim.api.nvim_buf_set_lines(buf, 0, -1, false, output)
			end
		end,
	})
end

-- Keybindings
vim.keymap.set("n", "<leader>mg", function()
	_G.run_mentor("guide", false)
end, { desc = "Mentor: Project Guide" })

vim.keymap.set("n", "<leader>mr", function()
	_G.run_mentor("review", true)
end, { desc = "Mentor: Review Code" })

vim.keymap.set("n", "<leader>mh", function()
	_G.run_mentor("hint", true)
end, { desc = "Mentor: Give Hint" })

vim.keymap.set("n", "<leader>ma", function()
	_G.run_mentor("check_arch", false)
end, { desc = "Mentor: Architecture Check" })

vim.keymap.set("n", "<leader>ms", function()
	_G.run_mentor("update_state", true)
	vim.cmd("checktime")
end, { desc = "Mentor: Update State & TODO" })

vim.keymap.set("n", "<leader>mc", function()
	_G.run_mentor("reset", false)
end, { desc = "Mentor: Clear AI Context" })
