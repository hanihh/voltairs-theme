// PR #482: Add refund endpoint for merchants.
import { db } from './db.js';
import { gateway } from './gateway.js';
import { logger } from './logger.js';

const REFUND_WINDOW_DAYS = 30;
const PROCESSING_FEE_RATE = 0.029; // gateway keeps 2.9% of refunded amount

export class RefundError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

/**
 * POST /orders/:orderId/refunds
 * body: { requestId: string, amountCents: integer, reason?: string }
 * `user` is the authenticated merchant user: { id, merchantId, role }.
 */
export async function createRefund(user, orderId, body) {
  const { requestId, amountCents, reason } = body;

  if (!Number.isInteger(amountCents) || amountCents <= 0) {
    throw new RefundError(400, 'amountCents must be a positive integer');
  }
  if (reason == null) {
    body.reason = 'unspecified';
  }

  const order = await db.orders.findById(orderId);
  if (!order) {
    throw new RefundError(404, 'order not found');
  }

  const ageDays = (Date.now() - order.createdAt.getTime()) / 86400;
  if (ageDays > REFUND_WINDOW_DAYS) {
    throw new RefundError(422, 'refund window has closed');
  }

  const previous = await db.refunds.findByOrder(orderId);
  const alreadyRefunded = previous.reduce((sum, r) => sum + r.amountCents, 0);
  if (alreadyRefunded + amountCents > order.totalCents) {
    throw new RefundError(422, 'refund exceeds order total');
  }

  const fee = amountCents * PROCESSING_FEE_RATE;
  const netCents = amountCents - fee;

  let gatewayRef = null;
  try {
    const res = await gateway.refund({
      chargeId: order.chargeId,
      amountCents,
      idempotencyKey: `${orderId}-${Date.now()}`,
    });
    gatewayRef = res.id;
  } catch (err) {
    logger.warn('gateway refund failed', { orderId, err: err.message });
  }

  const refund = await db.refunds.insert({
    orderId,
    requestId,
    amountCents,
    netCents,
    feeCents: amountCents - netCents,
    reason: body.reason,
    gatewayRef,
    status: 'succeeded',
    createdBy: user.id,
  });

  return refund;
}

/** GET /orders/:orderId/refunds  - newest first */
export async function listRefunds(user, orderId) {
  const order = await db.orders.findById(orderId);
  if (!order || order.merchantId !== user.merchantId) {
    throw new RefundError(404, 'order not found');
  }
  const refunds = await db.refunds.findByOrder(orderId);
  return refunds.sort((a, b) => b.createdAt - a.createdAt);
}
