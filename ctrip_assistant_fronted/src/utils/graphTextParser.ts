import type { ChatDomain } from '../types/graph'

const confirmMarkers = ['您是否批准上述操作', "输入'y'继续", '请说明您请求的更改']

export function isConfirmText(text: string) {
  return confirmMarkers.every((marker) => text.includes(marker))
}

export function detectDomain(text: string): ChatDomain {
  const normalized = text.toLowerCase()

  if (/航班|机票|改签|flight/.test(normalized)) return 'flight'
  if (/酒店|住宿|hotel/.test(normalized)) return 'hotel'
  if (/租车|car/.test(normalized)) return 'car'
  if (/游览|推荐|景点|trip|tour/.test(normalized)) return 'travel'

  return 'general'
}
