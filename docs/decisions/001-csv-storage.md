# 001: Store entries in CSV files

- Date: 2026-12-26
- Status: Accepted

## Context

One person logs a few numbers a day and wants to study the timestamps later with other tools.

## Decision

Each goal has one CSV file in a folder on the Pi, outside the container.

## Why

A CSV opens in any spreadsheet or script and is easy to copy off the Pi. SQLite was rejected because it adds an export step, and a year of entries is small enough to read in full on each request.

## Consequences

Analysis and backups are simple. Only one server process may write to the files, and deleting an entry rewrites the whole file.
