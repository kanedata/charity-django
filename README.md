# charity-django

[![python](https://github.com/kanedata/charity-django/actions/workflows/python.yml/badge.svg)](https://github.com/kanedata/charity-django/actions/workflows/python.yml)

A set of repositories for importing and using UK and Ireland charity data in a django app


## Create release

```sh
hatch version <minor|patch|major>  # update the version
git tag vX.X.X  # create a git tag
git push origin vX.X.X  # push the new tag
gh release create vX.X.X --verify-tag --generate-notes  # create the new release
```