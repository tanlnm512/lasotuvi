import { describe, it, expect } from 'vitest';
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT } from './helpers';

describe('Data rules — mọi file phải khai báo nguồn tài liệu', () => {
  const RULES_DIR = join(ROOT, 'data/rules');
  const KINH_DICH_DIR = join(ROOT, 'data/kinh-dich');
  const files = readdirSync(RULES_DIR).filter((f) => f.endsWith('.json'));
  const filesKinhDich = readdirSync(KINH_DICH_DIR).filter((f) => f.endsWith('.json'));

  it('có ít nhất 10 file rules và 2 file kinh-dich', () => {
    expect(files.length).toBeGreaterThanOrEqual(10);
    expect(filesKinhDich.length).toBeGreaterThanOrEqual(2);
  });

  for (const [thuMuc, file] of [
    ...files.map((f) => [RULES_DIR, f] as const),
    ...filesKinhDich.map((f) => [KINH_DICH_DIR, f] as const),
  ]) {
    it(`${file} có trường "source" không rỗng`, () => {
      const json = JSON.parse(readFileSync(join(thuMuc, file), 'utf-8'));
      expect(typeof json.source).toBe('string');
      expect((json.source as string).trim().length).toBeGreaterThan(10);
    });
  }

  it('vectors.json khai báo nguồn mốc neo', () => {
    const json = JSON.parse(readFileSync(join(ROOT, 'tests/vectors.json'), 'utf-8'));
    expect((json.source as string).trim().length).toBeGreaterThan(10);
    expect((json.moCotNgayGiapTy.nguon as string).trim().length).toBeGreaterThan(10);
  });
});
