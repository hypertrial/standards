# Example for a package using GNU Make 3.81+, a POSIX shell and npm.
# Copy into the project root and adapt to the project's locked toolchain.
# The host project supplies package-lock.json and the named npm scripts.
# Run setup first. Scripts must propagate errors, including empty required
# suites and inconclusive results. Keep pre/post hooks free of duplicate checks.

.DEFAULT_GOAL := help
.PHONY: help setup build test lint format format-check typecheck check verify ci clean

# Require each named script even when .npmrc allows missing scripts.
RUN_REQUIRED := npm run --if-present=false

help:
	@printf '%s\n' \
	  'Requires Node.js and npm. Run setup before building or checking.' \
	  'help          Show commands without changing files' \
	  'setup         Recreate node_modules from the lockfile (uses network)' \
	  'build         Build the package in dist/' \
	  'test          Run the unit suite' \
	  'lint          Check source quality' \
	  'format        Rewrite source formatting' \
	  'format-check  Check formatting without edits' \
	  'typecheck     Check types without emitting files' \
	  'check         Run routine checks and unit tests' \
	  'verify        Build, test and check package imports, writing evidence/' \
	  'ci            Combine the build, routine checks and verification' \
	  'clean         Remove only dist/ and preserve evidence/'

setup:
	npm ci

# Each target calls the script with the same name. $@ is the current target.
build test lint format format-check typecheck:
	$(RUN_REQUIRED) $@

check: format-check lint typecheck test

# The host's verify script imports the built package in an isolated consumer,
# checks the expected exports and retains its result under evidence/.
# Make ensures build and test finish before that script runs.
verify: build test
	$(RUN_REQUIRED) verify

# A shared prerequisite runs once in the same Make invocation. Keep the npm
# scripts focused on their own tasks so they don't repeat these prerequisites.
ci: build check verify

# The project's clean script owns dist/ only. Never discard retained evidence.
clean:
	$(RUN_REQUIRED) clean
