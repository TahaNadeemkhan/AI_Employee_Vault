import { NextResponse } from 'next/server';
import { getVaultStats } from '@/lib/vault';

export async function GET() {
  const stats = getVaultStats();
  return NextResponse.json(stats);
}
