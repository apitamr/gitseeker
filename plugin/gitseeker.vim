" :GitSeeker opens gitseeker: in a floating window in Neovim, full screen in Vim.
if exists('g:loaded_gitseeker')
  finish
endif
let g:loaded_gitseeker = 1

if has('nvim')
  command! GitSeeker lua require('gitseeker').toggle()
else
  command! GitSeeker execute 'silent !gitseeker' | redraw! | checktime
endif
