import { describe, it, expect } from 'vitest'
import { ROADMAP_SCHEMA, EXAMPLE_ROADMAP_DATA } from '../roadmapSchema'

/**
 * roadmapSchema.js says "This schema must be used by both backend and frontend".
 * It is a hand-written shape description rather than real JSON Schema, so
 * nothing enforces that the bundled example still matches it. These tests do.
 */
describe('ROADMAP_SCHEMA', () => {
  it('declares the top-level keys the UI reads', () => {
    for (const key of ['roadmapTitle', 'company', 'candidate', 'recommendations', 'summary', 'totalSteps']) {
      expect(ROADMAP_SCHEMA).toHaveProperty(key)
    }
  })

  it('describes recommendations as a single-element template array', () => {
    expect(Array.isArray(ROADMAP_SCHEMA.recommendations)).toBe(true)
    expect(ROADMAP_SCHEMA.recommendations).toHaveLength(1)
  })
})

describe('EXAMPLE_ROADMAP_DATA', () => {
  it('carries every top-level key the schema declares', () => {
    for (const key of Object.keys(ROADMAP_SCHEMA)) {
      expect(EXAMPLE_ROADMAP_DATA, `missing "${key}"`).toHaveProperty(key)
    }
  })

  it('has a parseable generatedAt timestamp', () => {
    expect(Number.isNaN(Date.parse(EXAMPLE_ROADMAP_DATA.generatedAt))).toBe(false)
  })

  it('gives every recommendation the fields the template lists', () => {
    const template = ROADMAP_SCHEMA.recommendations[0]
    expect(EXAMPLE_ROADMAP_DATA.recommendations.length).toBeGreaterThan(0)
    for (const rec of EXAMPLE_ROADMAP_DATA.recommendations) {
      for (const key of Object.keys(template)) {
        expect(rec, `recommendation ${rec.id} missing "${key}"`).toHaveProperty(key)
      }
    }
  })

  it('keeps relevance a fraction between 0 and 1', () => {
    for (const rec of EXAMPLE_ROADMAP_DATA.recommendations) {
      expect(rec.relevance).toBeGreaterThanOrEqual(0)
      expect(rec.relevance).toBeLessThanOrEqual(1)
    }
  })

  it('numbers ranks contiguously from 1', () => {
    const ranks = EXAMPLE_ROADMAP_DATA.recommendations.map((r) => r.rank).sort((a, b) => a - b)
    expect(ranks).toEqual(ranks.map((_, i) => i + 1))
  })

  it('gives every resource a usable url', () => {
    for (const rec of EXAMPLE_ROADMAP_DATA.recommendations) {
      for (const res of rec.resources) {
        expect(() => new URL(res.url)).not.toThrow()
      }
    }
  })

  it('agrees with its own totalSteps count', () => {
    expect(EXAMPLE_ROADMAP_DATA.totalSteps).toBe(EXAMPLE_ROADMAP_DATA.recommendations.length)
  })
})
