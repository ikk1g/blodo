#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/syscall.h>
#include <webgpu/webgpu.h>
#include <webgpu/wgpu.h>
#include <wayland-client.h>
#include <fontconfig/fontconfig.h>
#include <ft2build.h>
#include FT_FREETYPE_H
static int fd=-1; static long long t0;
static long long now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000LL+t.tv_nsec;}
static void mark(const char*n,long long a){long long b=now();char s[160];int l=snprintf(s,sizeof s,"%s\t%ld\t%.3f\t%.3f\n",n,(long)syscall(SYS_gettid),(a-t0)/1e6,(b-a)/1e6);if(fd>=0&&write(fd,s,l)<0){}}
__attribute__((constructor))static void init(void){const char*p=getenv("SONDA_LOG");if(!p)return;fd=open(p,O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC,0600);const char*z=getenv("SONDA_T0");t0=z?atoll(z):now();mark("constructor",now());}
#define W(ret,name,params,args) ret name params { static ret(*real) params; if(!real) real=dlsym(RTLD_NEXT,#name); long long a=now(); ret rv_=real args; mark(#name,a); return rv_; }
#define V(name,params,args) void name params { static void(*real) params; if(!real) real=dlsym(RTLD_NEXT,#name); long long a=now(); real args; mark(#name,a); }

W(WGPUStatus,wgpuAdapterGetLimits,(WGPUAdapter adapter, WGPULimits * limits),(adapter,limits))
V(wgpuAdapterRelease,(WGPUAdapter adapter),(adapter))
W(WGPUFuture,wgpuAdapterRequestDevice,(WGPUAdapter adapter, WGPUDeviceDescriptor const * descriptor, WGPURequestDeviceCallbackInfo callbackInfo),(adapter,descriptor,callbackInfo))
V(wgpuBindGroupLayoutRelease,(WGPUBindGroupLayout bindGroupLayout),(bindGroupLayout))
V(wgpuBindGroupRelease,(WGPUBindGroup bindGroup),(bindGroup))
W(void const *,wgpuBufferGetConstMappedRange,(WGPUBuffer buffer, size_t offset, size_t size),(buffer,offset,size))
W(void *,wgpuBufferGetMappedRange,(WGPUBuffer buffer, size_t offset, size_t size),(buffer,offset,size))
W(uint64_t,wgpuBufferGetSize,(WGPUBuffer buffer),(buffer))
W(WGPUFuture,wgpuBufferMapAsync,(WGPUBuffer buffer, WGPUMapMode mode, size_t offset, size_t size, WGPUBufferMapCallbackInfo callbackInfo),(buffer,mode,offset,size,callbackInfo))
V(wgpuBufferRelease,(WGPUBuffer buffer),(buffer))
V(wgpuBufferUnmap,(WGPUBuffer buffer),(buffer))
V(wgpuCommandBufferRelease,(WGPUCommandBuffer commandBuffer),(commandBuffer))
W(WGPURenderPassEncoder,wgpuCommandEncoderBeginRenderPass,(WGPUCommandEncoder commandEncoder, WGPURenderPassDescriptor const * descriptor),(commandEncoder,descriptor))
V(wgpuCommandEncoderCopyBufferToBuffer,(WGPUCommandEncoder commandEncoder, WGPUBuffer source, uint64_t sourceOffset, WGPUBuffer destination, uint64_t destinationOffset, uint64_t size),(commandEncoder,source,sourceOffset,destination,destinationOffset,size))
V(wgpuCommandEncoderCopyBufferToTexture,(WGPUCommandEncoder commandEncoder, WGPUTexelCopyBufferInfo const * source, WGPUTexelCopyTextureInfo const * destination, WGPUExtent3D const * copySize),(commandEncoder,source,destination,copySize))
V(wgpuCommandEncoderCopyTextureToBuffer,(WGPUCommandEncoder commandEncoder, WGPUTexelCopyTextureInfo const * source, WGPUTexelCopyBufferInfo const * destination, WGPUExtent3D const * copySize),(commandEncoder,source,destination,copySize))
W(WGPUCommandBuffer,wgpuCommandEncoderFinish,(WGPUCommandEncoder commandEncoder, WGPUCommandBufferDescriptor const * descriptor),(commandEncoder,descriptor))
V(wgpuCommandEncoderRelease,(WGPUCommandEncoder commandEncoder),(commandEncoder))
W(WGPUInstance,wgpuCreateInstance,(WGPUInstanceDescriptor const * descriptor),(descriptor))
W(WGPUBindGroup,wgpuDeviceCreateBindGroup,(WGPUDevice device, WGPUBindGroupDescriptor const * descriptor),(device,descriptor))
W(WGPUBindGroupLayout,wgpuDeviceCreateBindGroupLayout,(WGPUDevice device, WGPUBindGroupLayoutDescriptor const * descriptor),(device,descriptor))
W(WGPU_NULLABLE WGPUBuffer,wgpuDeviceCreateBuffer,(WGPUDevice device, WGPUBufferDescriptor const * descriptor),(device,descriptor))
W(WGPUCommandEncoder,wgpuDeviceCreateCommandEncoder,(WGPUDevice device, WGPUCommandEncoderDescriptor const * descriptor),(device,descriptor))
W(WGPUPipelineLayout,wgpuDeviceCreatePipelineLayout,(WGPUDevice device, WGPUPipelineLayoutDescriptor const * descriptor),(device,descriptor))
W(WGPURenderPipeline,wgpuDeviceCreateRenderPipeline,(WGPUDevice device, WGPURenderPipelineDescriptor const * descriptor),(device,descriptor))
W(WGPUSampler,wgpuDeviceCreateSampler,(WGPUDevice device, WGPUSamplerDescriptor const * descriptor),(device,descriptor))
W(WGPUShaderModule,wgpuDeviceCreateShaderModule,(WGPUDevice device, WGPUShaderModuleDescriptor const * descriptor),(device,descriptor))
W(WGPUTexture,wgpuDeviceCreateTexture,(WGPUDevice device, WGPUTextureDescriptor const * descriptor),(device,descriptor))
W(WGPUStatus,wgpuDeviceGetLimits,(WGPUDevice device, WGPULimits * limits),(device,limits))
W(WGPUQueue,wgpuDeviceGetQueue,(WGPUDevice device),(device))
W(WGPUBool,wgpuDevicePoll,(WGPUDevice device, WGPUBool wait, WGPUSubmissionIndex const *submissionIndex),(device,wait,submissionIndex))
W(WGPUFuture,wgpuDevicePopErrorScope,(WGPUDevice device, WGPUPopErrorScopeCallbackInfo callbackInfo),(device,callbackInfo))
V(wgpuDevicePushErrorScope,(WGPUDevice device, WGPUErrorFilter filter),(device,filter))
V(wgpuDeviceRelease,(WGPUDevice device),(device))
W(WGPUSurface,wgpuInstanceCreateSurface,(WGPUInstance instance, WGPUSurfaceDescriptor const * descriptor),(instance,descriptor))
W(size_t,wgpuInstanceEnumerateAdapters,(WGPUInstance instance, WGPUInstanceEnumerateAdapterOptions const *options, WGPUAdapter *adapters),(instance,options,adapters))
V(wgpuInstanceProcessEvents,(WGPUInstance instance),(instance))
V(wgpuInstanceRelease,(WGPUInstance instance),(instance))
W(WGPUFuture,wgpuInstanceRequestAdapter,(WGPUInstance instance, WGPURequestAdapterOptions const * options, WGPURequestAdapterCallbackInfo callbackInfo),(instance,options,callbackInfo))
V(wgpuPipelineLayoutRelease,(WGPUPipelineLayout pipelineLayout),(pipelineLayout))
V(wgpuQueueRelease,(WGPUQueue queue),(queue))
V(wgpuQueueSubmit,(WGPUQueue queue, size_t commandCount, WGPUCommandBuffer const * commands),(queue,commandCount,commands))
V(wgpuQueueWriteBuffer,(WGPUQueue queue, WGPUBuffer buffer, uint64_t bufferOffset, void const * data, size_t size),(queue,buffer,bufferOffset,data,size))
V(wgpuQueueWriteTexture,(WGPUQueue queue, WGPUTexelCopyTextureInfo const * destination, void const * data, size_t dataSize, WGPUTexelCopyBufferLayout const * dataLayout, WGPUExtent3D const * writeSize),(queue,destination,data,dataSize,dataLayout,writeSize))
V(wgpuRenderPassEncoderDraw,(WGPURenderPassEncoder renderPassEncoder, uint32_t vertexCount, uint32_t instanceCount, uint32_t firstVertex, uint32_t firstInstance),(renderPassEncoder,vertexCount,instanceCount,firstVertex,firstInstance))
V(wgpuRenderPassEncoderEnd,(WGPURenderPassEncoder renderPassEncoder),(renderPassEncoder))
V(wgpuRenderPassEncoderRelease,(WGPURenderPassEncoder renderPassEncoder),(renderPassEncoder))
V(wgpuRenderPassEncoderSetBindGroup,(WGPURenderPassEncoder renderPassEncoder, uint32_t groupIndex, WGPUBindGroup group, size_t dynamicOffsetCount, uint32_t const * dynamicOffsets),(renderPassEncoder,groupIndex,group,dynamicOffsetCount,dynamicOffsets))
V(wgpuRenderPassEncoderSetPipeline,(WGPURenderPassEncoder renderPassEncoder, WGPURenderPipeline pipeline),(renderPassEncoder,pipeline))
V(wgpuRenderPipelineRelease,(WGPURenderPipeline renderPipeline),(renderPipeline))
V(wgpuSamplerRelease,(WGPUSampler sampler),(sampler))
V(wgpuShaderModuleRelease,(WGPUShaderModule shaderModule),(shaderModule))
V(wgpuSurfaceCapabilitiesFreeMembers,(WGPUSurfaceCapabilities surfaceCapabilities),(surfaceCapabilities))
V(wgpuSurfaceConfigure,(WGPUSurface surface, WGPUSurfaceConfiguration const * config),(surface,config))
W(WGPUStatus,wgpuSurfaceGetCapabilities,(WGPUSurface surface, WGPUAdapter adapter, WGPUSurfaceCapabilities * capabilities),(surface,adapter,capabilities))
V(wgpuSurfaceGetCurrentTexture,(WGPUSurface surface, WGPUSurfaceTexture * surfaceTexture),(surface,surfaceTexture))
W(WGPUStatus,wgpuSurfacePresent,(WGPUSurface surface),(surface))
V(wgpuSurfaceRelease,(WGPUSurface surface),(surface))
V(wgpuSurfaceUnconfigure,(WGPUSurface surface),(surface))
W(WGPUTextureView,wgpuTextureCreateView,(WGPUTexture texture, WGPUTextureViewDescriptor const * descriptor),(texture,descriptor))
V(wgpuTextureRelease,(WGPUTexture texture),(texture))
V(wgpuTextureViewRelease,(WGPUTextureView textureView),(textureView))

W(struct wl_display*,wl_display_connect,(const char*n),(n))
W(int,wl_display_roundtrip,(struct wl_display*d),(d))
W(int,wl_display_read_events,(struct wl_display*d),(d))
W(int,wl_display_flush,(struct wl_display*d),(d))
W(FcBool,FcInit,(void),())
W(FcPattern*,FcFontMatch,(FcConfig*c,FcPattern*p,FcResult*r),(c,p,r))
W(FT_Error,FT_Init_FreeType,(FT_Library*l),(l))
W(FT_Error,FT_New_Face,(FT_Library l,const char*p,FT_Long i,FT_Face*f),(l,p,i,f))
W(FT_Error,FT_Render_Glyph,(FT_GlyphSlot s,FT_Render_Mode m),(s,m))
