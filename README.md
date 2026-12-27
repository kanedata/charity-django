# charity-django

[![python](https://github.com/kanedata/charity-django/actions/workflows/python.yml/badge.svg)](https://github.com/kanedata/charity-django/actions/workflows/python.yml)

A set of repositories for importing and using UK and Ireland charity data in a django app

## Companies House requests

`fetch_company` and the other `CompaniesHouseAPI` requests share the
[Companies House limit](https://developer-specs.company-information.service.gov.uk/guides/rateLimiting)
of 600 requests in any five minutes per API key within one Python process.
Large imports pause until a slot opens. If several workers use the same key,
coordinate them separately. HTTP errors, including 429, still reach the caller.

## Create release

```sh
hatch version <minor|patch|major>  # update the version
git tag vX.X.X  # create a git tag
git push origin vX.X.X  # push the new tag
gh release create vX.X.X --verify-tag --generate-notes  # create the new release
```