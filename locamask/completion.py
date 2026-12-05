"""Static shell completions for bash/zsh (`locamask completion bash|zsh`)."""
COMMANDS = ["set", "preset", "on", "off", "toggle", "status", "random", "nearby", "history", "export", "import", "init", "reset", "doctor", "serve", "browser", "extension-path", "completion"]
BASH_COMPLETION = """_locamask() {
  local cur="${COMP_WORDS[COMP_CWORD]}"
  COMPREPLY=( $(compgen -W "%s --help --version" -- "$cur") )
}
complete -F _locamask locamask
""" % " ".join(COMMANDS)
ZSH_COMPLETION = """#compdef locamask
_locamask() { local -a commands; commands=(%s); _arguments '1:command:($commands)' '*::arg:_normal' }
compdef _locamask locamask
""" % " ".join(f"{c}" for c in COMMANDS)

POWERSHELL_COMPLETION = """Register-ArgumentCompleter -CommandName locamask -ScriptBlock {
    param($wordToComplete)
    '%s'.Split(' ') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object { [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_) }
}
""" % " ".join(COMMANDS)
