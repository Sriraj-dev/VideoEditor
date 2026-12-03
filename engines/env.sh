# Video editor toolchain. Sourced from ~/.zshrc.
VEDIT_HOME="/Users/srirajdev/development/Content-Creation/VideoEditor"
export VEDIT_HOME
export PATH="$VEDIT_HOME/engines/bin:$VEDIT_HOME/engines/venv/bin:$VEDIT_HOME/engines/remotion/node_modules/.bin:$VEDIT_HOME/engines/TinyTeX/bin/universal-darwin:$PATH"
export PKG_CONFIG_PATH="$VEDIT_HOME/engines/pkgconfig:/opt/homebrew/lib/pkgconfig:/opt/homebrew/share/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
