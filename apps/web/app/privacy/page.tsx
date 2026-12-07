import { LegalDocument } from '../../components/legal/LegalDocument';
import { legalMetadata } from '../../lib/legal/legal-metadata';

export async function generateMetadata() {
  return legalMetadata('privacy');
}

export default function PrivacyPage() {
  return <LegalDocument kind="privacy" />;
}
