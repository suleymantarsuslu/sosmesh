import { LegalDocument } from '../../components/legal/LegalDocument';
import { legalMetadata } from '../../lib/legal/legal-metadata';

export async function generateMetadata() {
  return legalMetadata('terms');
}

export default function TermsPage() {
  return <LegalDocument kind="terms" />;
}
