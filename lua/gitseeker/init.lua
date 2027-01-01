-- Runs gitseeker in a floating terminal. gitseeker calls `open` over RPC when you press `e`.
local M = {}
local win

local function close()
  if win and vim.api.nvim_win_is_valid(win) then
    vim.api.nvim_win_close(win, true)
  end
  win = nil
end

local function geometry()
  local width, height = math.floor(vim.o.columns * 0.9), math.floor(vim.o.lines * 0.9)
  return {
    relative = "editor",
    width = width,
    height = height,
    col = math.floor((vim.o.columns - width) / 2),
    row = math.max(0, math.floor((vim.o.lines - height) / 2) - 1),
  }
end

-- The size of a cell as "8x17", or nil if the terminal around nvim does not say or is not one that
-- gitseeker draws pictures in.
local function cell_size()
  local shows = { rex = true, ghostty = true, WezTerm = true, kitty = true }
  if not vim.api.nvim_ui_send or vim.env.TMUX or not shows[vim.env.TERM_PROGRAM or ""] then
    return
  end
  local ok, size = pcall(function()
    local ffi = require("ffi")
    pcall(ffi.cdef, "int ioctl(int, unsigned long, ...);")
    local s = ffi.new("unsigned short[4]") -- rows, columns, width, height
    if ffi.C.ioctl(1, ffi.cast("unsigned long", vim.fn.has("linux") == 1 and 0x5413 or 0x40087468), s) ~= 0 then
      return
    end
    local w, h = math.floor(s[2] / s[1]), math.floor(s[3] / s[0])
    return w > 0 and h > 0 and ("%dx%d"):format(w, h) or nil
  end)
  return ok and size or nil
end

-- nvim does not show the pictures of a program in its terminal, so hand them to the terminal around it.
local function pass_pictures(buf, group)
  local parts, at, ids = {}, nil, {}
  local function wipe()
    for id in pairs(ids) do
      vim.api.nvim_ui_send(("\27_Ga=d,d=I,i=%s,q=2\27\\"):format(id))
    end
    ids = {}
  end
  vim.api.nvim_create_autocmd("TermRequest", {
    group = group,
    buffer = buf,
    callback = function(ev)
      local seq = ev.data.sequence
      if not vim.startswith(seq, "\27_G") then
        return
      end
      local keys = seq:match("^\27_G([^;]*)")
      if keys:find("a=") then
        parts, at = {}, ev.data.cursor
        ids[keys:match("i=(%d+)")] = keys:find("a=T") and true or nil
      end
      parts[#parts + 1] = seq .. "\27\\"
      -- A picture comes in pieces, which must not mix with what nvim draws.
      if keys:find("m=1") or not (at and win and vim.api.nvim_win_is_valid(win)) then
        return
      end
      local top = vim.api.nvim_win_call(win, function()
        return vim.fn.line("w0")
      end)
      -- Inside the border, and counted from 1.
      local cfg = vim.api.nvim_win_get_config(win)
      local row, col = cfg.row + 2 + at[1] - top, cfg.col + 2 + at[2]
      vim.api.nvim_ui_send(("\27[?2026h\0277\27[%d;%dH%s\0278\27[?2026l"):format(row, col, table.concat(parts)))
      parts, at = {}, nil
    end,
  })
  vim.api.nvim_create_autocmd("TabLeave", { group = group, callback = wipe })
  vim.api.nvim_create_autocmd("BufWipeout", { group = group, buffer = buf, callback = wipe })
end

function M.toggle()
  if win and vim.api.nvim_win_is_valid(win) then
    return close()
  end
  if vim.fn.executable("gitseeker") == 0 then
    return vim.notify("gitseeker is not on your PATH", vim.log.levels.ERROR)
  end
  -- The repository of the current file, or of the working directory for other buffers.
  local dir = vim.fn.expand("%:p:h")
  if vim.bo.buftype ~= "" or vim.fn.isdirectory(dir) == 0 then
    dir = vim.fn.getcwd()
  end
  local buf = vim.api.nvim_create_buf(false, true)
  vim.bo[buf].bufhidden = "wipe"
  win = vim.api.nvim_open_win(buf, true, vim.tbl_extend("error", geometry(), { style = "minimal", border = "rounded" }))
  local group = vim.api.nvim_create_augroup("gitseeker", { clear = true })
  vim.api.nvim_create_autocmd("VimResized", {
    group = group,
    callback = function()
      if win and vim.api.nvim_win_is_valid(win) then
        vim.api.nvim_win_set_config(win, geometry())
      end
    end,
  })
  -- Coming back from another window, keys go to gitseeker again and not to nvim. Later, because
  -- sidekick.nvim leaves insert mode right after it changes the window.
  vim.api.nvim_create_autocmd("WinEnter", {
    group = group,
    buffer = buf,
    callback = function()
      vim.schedule(function()
        if vim.api.nvim_get_current_buf() == buf then
          vim.cmd.startinsert()
        end
      end)
    end,
  })
  local cell = cell_size()
  if cell then
    pass_pictures(buf, group)
  end
  vim.fn.jobstart({ "gitseeker", dir }, {
    term = true,
    env = { GITSEEKER_CELL = cell or "" },
    on_exit = function(_, code)
      -- Keep the window on failure, so the error can be read.
      -- Close the window, not the buffer: without a listed buffer nvim would keep the window, empty.
      if code == 0 then
        for _, w in ipairs(vim.fn.win_findbuf(buf)) do
          vim.api.nvim_win_close(w, true)
        end
      end
      vim.cmd.checktime()
    end,
  })
  vim.cmd.startinsert()
end

function M.open(path)
  -- Later: the window cannot change while nvim is answering this call.
  vim.schedule(function()
    close()
    vim.cmd.stopinsert()
    vim.cmd.edit(vim.fn.fnameescape(path))
  end)
  return ""
end

return M
