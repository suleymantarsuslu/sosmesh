'use client';

import Link from 'next/link';

import { legalCopy, legalDataRows, type LegalKind } from '../../lib/legal/legal-content';
import { SosMeshLogo } from '../brand/SosMeshLogo';
import { LocaleSwitcher } from '../i18n/LocaleSwitcher';
import { useOperatorPreferences } from '../operator/OperatorPreferencesProvider';

const NAV_ITEMS: { href: string; kind: LegalKind; labelKey: string }[] = [
  { href: '/privacy', kind: 'privacy', labelKey: 'web.legal.navPrivacy' },
  { href: '/terms', kind: 'terms', labelKey: 'web.legal.navTerms' },
  {
    href: '/account-deletion',
    kind: 'accountDeletion',
    labelKey: 'web.legal.navAccountDeletion',
  },
];

function Paragraphs({ texts }: { texts: string[] }) {
  return (
    <>
      {texts.map((text) => (
        <p key={text}>{text}</p>
      ))}
    </>
  );
}

function BulletList({ items }: { items: string[] }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

function PrivacyBody({ locale }: { locale: 'tr' | 'en' }) {
  const copy = legalCopy(locale).privacy;
  const rows = legalDataRows(locale);

  return (
    <>
      <section>
        <h2>{copy.summaryTitle}</h2>
        <p>{copy.summaryBody}</p>
      </section>
      <section>
        <h2>{copy.dataTitle}</h2>
        <p>{copy.dataIntro}</p>
        <div className="legal-table-wrap">
          <table className="legal-table">
            <caption>{copy.dataTableCaption}</caption>
            <thead>
              <tr>
                <th scope="col">{copy.dataColField}</th>
                <th scope="col">{copy.dataColLocation}</th>
                <th scope="col">{copy.dataColPurpose}</th>
                <th scope="col">{copy.dataColAccess}</th>
                <th scope="col">{copy.dataColRetention}</th>
                <th scope="col">{copy.dataColDeletion}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.field}>
                  <th scope="row">{row.field}</th>
                  <td>{row.location}</td>
                  <td>{row.purpose}</td>
                  <td>{row.access}</td>
                  <td>{row.retention}</td>
                  <td>{row.deletion}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <BulletList items={copy.dataNotes} />
      </section>
      <section>
        <h2>{copy.consentTitle}</h2>
        <BulletList items={copy.consentItems} />
      </section>
      <section>
        <h2>{copy.retentionTitle}</h2>
        <p>{copy.retentionBody}</p>
        <p>
          <Link href="/account-deletion">{copy.retentionLink}</Link>
        </p>
      </section>
      <section>
        <h2>{copy.rightsTitle}</h2>
        <p>{copy.rightsBody}</p>
      </section>
      <section>
        <h2>{copy.contactTitle}</h2>
        <p>
          {copy.contactSecurityPrefix}{' '}
          <a
            href="https://github.com/suleymantarsuslu/sosmesh/blob/main/SECURITY.md"
            rel="noopener noreferrer"
          >
            {copy.contactSecurityLink}
          </a>
          {copy.contactSecuritySuffix}
        </p>
        <p>{copy.contactSupportBody}</p>
      </section>
    </>
  );
}

function TermsBody({ locale }: { locale: 'tr' | 'en' }) {
  const copy = legalCopy(locale).terms;

  return (
    <>
      <section>
        <h2>{copy.warningTitle}</h2>
        <p>{copy.warningBody}</p>
      </section>
      <section>
        <h2>{copy.natureTitle}</h2>
        <BulletList items={copy.natureItems} />
      </section>
      <section>
        <h2>{copy.obligationsTitle}</h2>
        <BulletList items={copy.obligationsItems} />
      </section>
      <section>
        <h2>{copy.privacyTitle}</h2>
        <p>
          {copy.privacyBodyPrefix} <Link href="/privacy">{copy.privacyLink}</Link>
          {copy.privacyBodySuffix}
        </p>
      </section>
      <section>
        <h2>{copy.supportTitle}</h2>
        <p>{copy.supportBody}</p>
      </section>
      <section>
        <h2>{copy.liabilityTitle}</h2>
        <p>{copy.liabilityBody}</p>
      </section>
    </>
  );
}

function AccountDeletionBody({ locale }: { locale: 'tr' | 'en' }) {
  const copy = legalCopy(locale).accountDeletion;

  return (
    <>
      <Paragraphs texts={copy.intro} />
      <section>
        <h2>{copy.noAccountTitle}</h2>
        <p>{copy.noAccountBody}</p>
      </section>
      <section>
        <h2>{copy.operatorTitle}</h2>
        <Paragraphs texts={copy.operatorBody} />
        <p>
          <code>{copy.operatorErasePath}</code>
        </p>
        <p>
          <code>{copy.operatorExportPath}</code>
        </p>
      </section>
      <section>
        <h2>{copy.accountlessTitle}</h2>
        <Paragraphs texts={copy.accountlessBody} />
      </section>
      <section>
        <h2>{copy.deviceTitle}</h2>
        <p>{copy.deviceBody}</p>
      </section>
    </>
  );
}

export function LegalDocument({ kind }: { kind: LegalKind }) {
  const { t, locale } = useOperatorPreferences();
  const titleKey =
    kind === 'privacy'
      ? 'web.legal.privacy.title'
      : kind === 'terms'
        ? 'web.legal.terms.title'
        : 'web.legal.accountDeletion.title';

  return (
    <div className="marketing-page legal-page" data-testid={`legal-page-${kind}`}>
      <header className="marketing-nav" data-testid="legal-nav">
        <Link className="marketing-nav__brand" href="/" data-testid="legal-home-link">
          <SosMeshLogo size={40} priority />
          <strong>{t('web.shell.brand')}</strong>
        </Link>
        <nav className="marketing-nav__links" aria-label={t('web.legal.navLabel')}>
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={item.kind === kind ? 'page' : undefined}
            >
              {t(item.labelKey)}
            </Link>
          ))}
        </nav>
        <div className="marketing-nav__actions">
          <LocaleSwitcher className="marketing-home__locale" />
          <Link
            className="ui-button ui-button--primary marketing-home__nav-login"
            href="/operator/login"
          >
            {t('web.marketing.operatorLoginCta')}
          </Link>
        </div>
      </header>

      <main className="legal-main">
        <article className="legal-article">
          <p className="warning-banner legal-draft-banner" role="note" data-testid="legal-draft-banner">
            {t('web.legal.draftBanner')}
          </p>
          <h1>{t(titleKey)}</h1>
          {kind === 'privacy' ? (
            <PrivacyBody locale={locale} />
          ) : kind === 'terms' ? (
            <TermsBody locale={locale} />
          ) : (
            <AccountDeletionBody locale={locale} />
          )}
        </article>
      </main>

      <footer className="marketing-footer">
        <div className="marketing-footer__inner">
          <div className="marketing-footer__brand">
            <SosMeshLogo size={36} />
            <strong>{t('web.shell.brand')}</strong>
          </div>
          <nav className="marketing-footer__links" aria-label={t('web.marketing.footerLegalNav')}>
            {NAV_ITEMS.map((item) => (
              <Link key={item.href} href={item.href}>
                {t(item.labelKey)}
              </Link>
            ))}
          </nav>
          <p>
            <strong>{t('web.marketing.not112Important')}</strong> {t('web.marketing.footerNot112')}
          </p>
        </div>
      </footer>
    </div>
  );
}
