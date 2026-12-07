import type { Metadata } from 'next';
import { cookies } from 'next/headers';

import {
  DEFAULT_LOCALE,
  LOCALE_COOKIE_NAME,
  translate,
  type OperatorLocale,
} from '../i18n/operator-messages';

import type { LegalKind } from './legal-content';

const META_KEYS: Record<LegalKind, { title: string; description: string }> = {
  privacy: {
    title: 'web.legal.privacy.metaTitle',
    description: 'web.legal.privacy.metaDescription',
  },
  terms: {
    title: 'web.legal.terms.metaTitle',
    description: 'web.legal.terms.metaDescription',
  },
  accountDeletion: {
    title: 'web.legal.accountDeletion.metaTitle',
    description: 'web.legal.accountDeletion.metaDescription',
  },
};

async function localeFromCookie(): Promise<OperatorLocale> {
  const jar = await cookies();
  const value = jar.get(LOCALE_COOKIE_NAME)?.value;
  return value === 'tr' || value === 'en' ? value : DEFAULT_LOCALE;
}

export async function legalMetadata(kind: LegalKind): Promise<Metadata> {
  const locale = await localeFromCookie();
  const keys = META_KEYS[kind];
  return {
    title: translate(locale, keys.title),
    description: translate(locale, keys.description),
  };
}
