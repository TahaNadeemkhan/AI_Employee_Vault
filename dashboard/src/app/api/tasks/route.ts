import { NextResponse } from 'next/server';
import { getPendingTasks } from '@/lib/vault';

export async function GET() {
  const tasks = getPendingTasks();
  return NextResponse.json(tasks);
}
