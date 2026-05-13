export interface GraphRequest {
  user_input: string
  config: {
    configurable: {
      passenger_id: string
      thread_id: string
    }
  }
}

export interface GraphResponse {
  assistant: string
}

export type ChatDomain = 'general' | 'flight' | 'hotel' | 'car' | 'travel'
