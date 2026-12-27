# Hypertrial Standards

**[Make command standard · v0.1.0](standards/make.md)** · **[Terminology standard · Unreleased](standards/terminology.md)** · [Annotated Makefile](examples/Makefile) · [Agent guide](AGENTS.md) · [Changes](CHANGELOG.md)

Use the same commands to work in different repositories. Each project keeps its own tools and decides which capabilities apply. The [command standard](standards/make.md) defines what callers can expect.

The [Assurance Engineering Handbook](https://github.com/hypertrial/handbook) shows how to choose verification claims and evaluate the results. [Chapter 06](https://github.com/hypertrial/handbook/blob/a78d29b71080906a2e307195c416dcdfb1af650d/guide/chapters/06-repository-interface.md) applies these twelve commands and describes extensions for data projects.

## Which command should I run?

| I want to… | Run |
| --- | --- |
| See the prerequisites, commands and side effects | `make` or `make help` |
| Prepare the environment | `make setup` |
| Produce the main artifact | `make build` |
| Run the usual tests | `make test` |
| Inspect style, formatting or types | `make lint`, `make format-check`, `make typecheck` |
| Apply formatting to source files | `make format` |
| Get routine feedback on a change | `make check` |
| Evaluate the project's stated claims | `make verify` |
| Run the combined automated checks | `make ci` |
| Remove disposable build outputs | `make clean` |
| Run or watch the project locally while developing, if the project provides it | `make dev` |

For example, a package can pass every unit test and still omit a file from its distribution. Use `test` to exercise the code, `check` to run routine quality checks as well, and `verify` to exercise a claim such as “a consumer can import the built package.” Use `ci` to combine those checks with the build.

## Adopt the standard

1. List the commands that already run locally and in CI. Map each applicable target to its native command. Record missing checks separately from capabilities outside the project's scope.
2. Add a root Makefile or document the equivalent interface and why it fits the project. Adapt the [example](examples/Makefile) to the project's own tools. This repository contains documentation and an example, so run project commands in the adopting repository.
3. Document prerequisites, side effects and the claims that `verify` checks. Run the [acceptance checks](standards/make.md#acceptance-checks) in a disposable checkout.
4. Add the following references to your existing instructions. Include links to any project-specific exceptions.

**For the project README**

```markdown
We follow [Hypertrial Make v0.1.0](https://github.com/hypertrial/standards/blob/v0.1.0/standards/make.md).
Run `make help` for this project's commands and prerequisites.
```

**For the project's AGENTS.md**

```markdown
Follow [Hypertrial Make v0.1.0](https://github.com/hypertrial/standards/blob/v0.1.0/standards/make.md).
Read the local command mapping before running checks. Report required
checks that failed, could not run or gave inconclusive results.
```

Adjust the help instruction if your project uses an equivalent interface.

### Test the npm example

The example uses `npm run --if-present=false` so a missing script always fails, even when npm is configured to skip it. In a disposable project where `make ci` passes, set `if-present=true` in `.npmrc` and remove the `lint` script from `package.json`. Run `make lint`, `make check` and `make ci` separately. Each must exit nonzero and identify the missing script.

## Terminology standard

The [terminology standard](standards/terminology.md) gives one word to each concept in a data investigation, which checks a dataset's stated numbers against its records. Add this to the project's README or AGENTS.md. No release tag includes the standard yet, so replace `<commit>` with a commit SHA. Pin a release tag once one exists.

```markdown
We follow the [Hypertrial terminology standard](https://github.com/hypertrial/standards/blob/<commit>/standards/terminology.md).
```

## Releases

Pin a release tag in project instructions. While the Make standard is at version 0.x, a minor release may change its contract. The terminology standard is unreleased, so pin a commit. Patch releases clarify existing behavior. Review the [changelog](CHANGELOG.md) and update the pin deliberately.

Released under the [MIT license](LICENSE).
