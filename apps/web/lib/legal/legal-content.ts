import contentEn from '../../../../docs/ux/content-en.json';
import contentTr from '../../../../docs/ux/content-tr.json';

import { type OperatorLocale } from '../i18n/operator-messages';

export type LegalKind = 'privacy' | 'terms' | 'accountDeletion';

export type LegalDataRow = {
  field: string;
  location: string;
  purpose: string;
  access: string;
  retention: string;
  deletion: string;
};

type LegalMessages = (typeof contentTr)['web']['legal'];

const LEGAL: Record<OperatorLocale, LegalMessages> = {
  tr: contentTr.web.legal,
  en: contentEn.web.legal as LegalMessages,
};

export function legalCopy(locale: OperatorLocale): LegalMessages {
  return LEGAL[locale];
}

export function legalDataRows(locale: OperatorLocale): LegalDataRow[] {
  return legalCopy(locale).privacy.dataRows as LegalDataRow[];
}
