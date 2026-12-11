import { readFileSync } from 'node:fs';
import path from 'node:path';

import { describe, expect, it } from 'vitest';

import contentEn from '../../../../docs/ux/content-en.json';
import contentTr from '../../../../docs/ux/content-tr.json';

const WEB_ROOT = path.join(__dirname, '../..');

function collectKeys(value: unknown, prefix = ''): string[] {
  if (Array.isArray(value)) {
    return value.flatMap((item, index) => collectKeys(item, `${prefix}[${index}]`));
  }
  if (typeof value === 'object' && value !== null) {
    return Object.entries(value as Record<string, unknown>).flatMap(([key, child]) =>
      collectKeys(child, prefix ? `${prefix}.${key}` : key)
    );
  }
  return [prefix];
}

describe('public legal routes', () => {
  it('keeps middleware auth limited to /operator paths', () => {
    const source = readFileSync(path.join(WEB_ROOT, 'middleware.ts'), 'utf8');
    expect(source).toContain("matcher: ['/operator/:path*']");
    expect(source).toContain("if (!pathname.startsWith('/operator'))");
    expect(source).not.toContain('/privacy');
    expect(source).not.toContain('/terms');
    expect(source).not.toContain('/account-deletion');
  });

  it('has a page module for each public legal path', () => {
    for (const route of ['privacy', 'terms', 'account-deletion']) {
      const page = readFileSync(path.join(WEB_ROOT, 'app', route, 'page.tsx'), 'utf8');
      expect(page).toContain('LegalDocument');
    }
  });

  it('keeps Turkish and English legal copy keys in parity', () => {
    const trKeys = collectKeys(contentTr.web.legal).sort();
    const enKeys = collectKeys(contentEn.web.legal).sort();
    expect(enKeys).toEqual(trKeys);
  });
});
