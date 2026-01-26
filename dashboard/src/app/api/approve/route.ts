import { NextResponse } from 'next/server';
import { approveTask } from '@/lib/vault';

export async function POST(request: Request) {
  const { filename } = await request.json();
  const success = approveTask(filename);
  
  if (success) {
    return NextResponse.json({ success: true });
  } else {
    return NextResponse.json({ success: false, error: 'File not found' }, { status: 404 });
  }
}
