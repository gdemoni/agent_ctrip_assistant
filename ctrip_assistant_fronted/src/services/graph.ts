import { http } from './http'
import type { GraphRequest, GraphResponse } from '../types/graph'

export async function executeGraph(payload: GraphRequest) {
  const { data } = await http.post<GraphResponse>('/api/graph/', payload)
  return data
}
