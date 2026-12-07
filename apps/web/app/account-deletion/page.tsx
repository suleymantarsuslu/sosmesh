import { LegalDocument } from '../../components/legal/LegalDocument';
import { legalMetadata } from '../../lib/legal/legal-metadata';

export async function generateMetadata() {
  return legalMetadata('accountDeletion');
}

export default function AccountDeletionPage() {
  return <LegalDocument kind="accountDeletion" />;
}
