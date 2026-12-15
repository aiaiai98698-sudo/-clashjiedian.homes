export interface MultiplierRowInput {
  label: string
  usageGb: number
  multiplier: number
}

export interface MultiplierResult {
  valid: boolean
  error?: string
  totalActualGb: number
  totalDeductedGb: number
  remainingGb: number
  nominalAvailableGb: number
}

/**
 * Compute deducted traffic under fixed or multi-node multipliers.
 * Formula: deducted = sum(actualUsage * multiplier); remaining = quota - deducted.
 */
export function calculateTrafficMultiplier(
  planQuotaGb: number,
  rows: MultiplierRowInput[]
): MultiplierResult {
  if (!Number.isFinite(planQuotaGb) || planQuotaGb <= 0) {
    return {
      valid: false,
      error: '套餐名义流量必须为大于 0 的有限数值',
      totalActualGb: 0,
      totalDeductedGb: 0,
      remainingGb: 0,
      nominalAvailableGb: 0,
    }
  }
  if (!rows.length) {
    return {
      valid: false,
      error: '请至少保留一条节点用量记录',
      totalActualGb: 0,
      totalDeductedGb: 0,
      remainingGb: planQuotaGb,
      nominalAvailableGb: planQuotaGb,
    }
  }

  let totalActual = 0
  let totalDeducted = 0
  let weightedMultDenominator = 0

  for (const r of rows) {
    if (!Number.isFinite(r.usageGb) || r.usageGb < 0) {
      return {
        valid: false,
        error: `「${r.label}」实际使用流量不能为负数或无效数字`,
        totalActualGb: 0,
        totalDeductedGb: 0,
        remainingGb: 0,
        nominalAvailableGb: 0,
      }
    }
    if (!Number.isFinite(r.multiplier) || r.multiplier <= 0) {
      return {
        valid: false,
        error: `「${r.label}」流量倍率必须大于 0`,
        totalActualGb: 0,
        totalDeductedGb: 0,
        remainingGb: 0,
        nominalAvailableGb: 0,
      }
    }
    totalActual += r.usageGb
    totalDeducted += r.usageGb * r.multiplier
    weightedMultDenominator += r.usageGb
  }

  const effectiveMult =
    weightedMultDenominator > 0 ? totalDeducted / weightedMultDenominator : rows[0].multiplier

  return {
    valid: true,
    totalActualGb: Number(totalActual.toFixed(2)),
    totalDeductedGb: Number(totalDeducted.toFixed(2)),
    remainingGb: Number((planQuotaGb - totalDeducted).toFixed(2)),
    nominalAvailableGb: Number((planQuotaGb / effectiveMult).toFixed(2)),
  }
}

export interface PlanCostInput {
  billingCycle: '月付' | '季付' | '半年付' | '年付' | '一次性付费'
  actualPaymentCny: number | null
  trafficGb: number | null
  trafficCycle: '每月' | '1年' | '一次性' | null
  expectedMonthlyGb?: number
}

export interface PlanCostResult {
  valid: boolean
  reason?: string
  monthlyEquivalentCny: number | null
  nominalCostPerGb: number | null
  estimatedMonths?: number | null
}

/**
 * Calculate nominal cost metrics strictly respecting billing and traffic reset cycles.
 * Rejects missing actual payment or ambiguous traffic cycles instead of fabricating estimates.
 */
export function calculatePlanNominalCost(input: PlanCostInput): PlanCostResult {
  if (input.actualPaymentCny === null || !Number.isFinite(input.actualPaymentCny) || input.actualPaymentCny <= 0) {
    return {
      valid: false,
      reason: '缺少实际付款总价，不能由折合月价反推支付总额',
      monthlyEquivalentCny: null,
      nominalCostPerGb: null,
    }
  }
  if (input.trafficGb === null || !Number.isFinite(input.trafficGb) || input.trafficGb <= 0) {
    return {
      valid: false,
      reason: '套餐流量额度缺失或未知，无法计算名义单位流量成本',
      monthlyEquivalentCny: null,
      nominalCostPerGb: null,
    }
  }
  if (!input.trafficCycle) {
    return {
      valid: false,
      reason: '流量重置周期未知，拒绝将未知周期混同为每月重置',
      monthlyEquivalentCny: null,
      nominalCostPerGb: null,
    }
  }

  let monthlyEq: number | null = null
  let totalPeriodGb: number | null = null

  if (input.billingCycle === '月付' && input.trafficCycle === '每月') {
    monthlyEq = input.actualPaymentCny
    totalPeriodGb = input.trafficGb
  } else if (input.billingCycle === '季付' && input.trafficCycle === '每月') {
    monthlyEq = Number((input.actualPaymentCny / 3).toFixed(2))
    totalPeriodGb = input.trafficGb * 3
  } else if (input.billingCycle === '半年付' && input.trafficCycle === '每月') {
    monthlyEq = Number((input.actualPaymentCny / 6).toFixed(2))
    totalPeriodGb = input.trafficGb * 6
  } else if (input.billingCycle === '年付' && input.trafficCycle === '每月') {
    monthlyEq = Number((input.actualPaymentCny / 12).toFixed(2))
    totalPeriodGb = input.trafficGb * 12
  } else if (input.billingCycle === '年付' && input.trafficCycle === '1年') {
    monthlyEq = Number((input.actualPaymentCny / 12).toFixed(2))
    totalPeriodGb = input.trafficGb
  } else if (input.billingCycle === '一次性付费' && input.trafficCycle === '一次性') {
    monthlyEq = null
    totalPeriodGb = input.trafficGb
  } else {
    return {
      valid: false,
      reason: '付款周期与流量周期组合暂不支持直接换算',
      monthlyEquivalentCny: null,
      nominalCostPerGb: null,
    }
  }

  const nominalPerGb = Number((input.actualPaymentCny / totalPeriodGb).toFixed(3))
  let estimatedMonths: number | null = null
  if (
    input.billingCycle === '一次性付费' &&
    input.expectedMonthlyGb !== undefined &&
    Number.isFinite(input.expectedMonthlyGb) &&
    input.expectedMonthlyGb > 0
  ) {
    estimatedMonths = Number((input.trafficGb / input.expectedMonthlyGb).toFixed(1))
  }

  return {
    valid: true,
    monthlyEquivalentCny: monthlyEq,
    nominalCostPerGb: nominalPerGb,
    estimatedMonths,
  }
}

export interface ShortDramaCostInput {
  episodes: number
  secondsPerEpisode: number
  retryFactor: number
  costPerSecond: number
  membershipCny: number
  assetsCny: number
  audioCny: number
  laborCny: number
  otherCny: number
}

export interface ShortDramaCostResult {
  valid: boolean
  error?: string
  estimatedBilledSeconds: number
  videoGenerationCostCny: number
  totalBudgetCny: number
  costPerEpisodeCny: number
}

export function calculateShortDramaBudget(input: ShortDramaCostInput): ShortDramaCostResult {
  const nums = [
    input.episodes,
    input.secondsPerEpisode,
    input.retryFactor,
    input.costPerSecond,
    input.membershipCny,
    input.assetsCny,
    input.audioCny,
    input.laborCny,
    input.otherCny,
  ]
  if (nums.some((n) => !Number.isFinite(n) || n < 0)) {
    return {
      valid: false,
      error: '所有输入项不能为负数或非数字',
      estimatedBilledSeconds: 0,
      videoGenerationCostCny: 0,
      totalBudgetCny: 0,
      costPerEpisodeCny: 0,
    }
  }
  if (input.episodes < 1 || input.secondsPerEpisode <= 0 || input.retryFactor < 1) {
    return {
      valid: false,
      error: '集数须 ≥ 1，每集有效时长须 > 0，生成及返工系数须 ≥ 1',
      estimatedBilledSeconds: 0,
      videoGenerationCostCny: 0,
      totalBudgetCny: 0,
      costPerEpisodeCny: 0,
    }
  }

  const billedSec = Number((input.episodes * input.secondsPerEpisode * input.retryFactor).toFixed(1))
  const genCost = Number((billedSec * input.costPerSecond).toFixed(2))
  const total = Number(
    (
      genCost +
      input.membershipCny +
      input.assetsCny +
      input.audioCny +
      input.laborCny +
      input.otherCny
    ).toFixed(2)
  )
  const perEp = Number((total / input.episodes).toFixed(2))

  return {
    valid: true,
    estimatedBilledSeconds: billedSec,
    videoGenerationCostCny: genCost,
    totalBudgetCny: total,
    costPerEpisodeCny: perEp,
  }
}
