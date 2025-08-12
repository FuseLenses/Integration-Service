from typing import Optional, Dict, Any
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from apps.flows.models import FlowRun, IntegrationLog


class BaseChannelService:
    """Base class for all channel services with common functionality"""
    
    def __init__(self, flow_run: Optional[FlowRun] = None):
        self.flow_run = flow_run
        self.client = httpx.AsyncClient(timeout=30.0)
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def _request(
        self,
        method: str,
        url: str,
        *,
        step: str,
        direction: str = IntegrationLog.OUT,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, Any]] = None
    ) -> httpx.Response:
        """
        Make an HTTP request with automatic retry, logging and error handling
        
        Args:
            method: HTTP method (GET, POST, etc)
            url: Full URL to request
            step: Current step name for logging
            direction: Request direction (IN/OUT) for logging
            data: Request body data
            params: URL parameters
            headers: Request headers
            
        Returns:
            httpx.Response object
            
        Raises:
            httpx.HTTPError: If request fails after retries
        """
        start_time = httpx.get_timer()
        
        try:
            response = await self.client.request(
                method,
                url,
                json=data,
                params=params,
                headers=headers
            )
            response.raise_for_status()
            
            duration = int((httpx.get_timer() - start_time) * 1000)
            
            if self.flow_run:
                # Log the request details
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step=step,
                    direction=direction,
                    channel=self.channel_name,
                    endpoint=url,
                    status='success',
                    http_code=response.status_code,
                    duration_ms=duration,
                    request_json=data,
                    response_json=response.json() if response.headers.get('content-type', '').startswith('application/json') else None,
                    dedupe_key=f"{self.channel_name}:{step}:{self.flow_run.id}"
                )
                
            return response
            
        except httpx.HTTPError as e:
            duration = int((httpx.get_timer() - start_time) * 1000)
            
            if self.flow_run:
                # Log the error
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step=step,
                    direction=direction,
                    channel=self.channel_name,
                    endpoint=url,
                    status='error',
                    http_code=e.response.status_code if hasattr(e, 'response') else None,
                    duration_ms=duration,
                    request_json=data,
                    response_json=e.response.json() if hasattr(e, 'response') and e.response.headers.get('content-type', '').startswith('application/json') else None,
                    message=str(e),
                    dedupe_key=f"{self.channel_name}:{step}:{self.flow_run.id}"
                )
            
            raise

    @property
    def channel_name(self) -> str:
        """Return the channel name - must be implemented by subclasses"""
        raise NotImplementedError()
