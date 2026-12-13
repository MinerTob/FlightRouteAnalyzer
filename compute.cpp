#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include "vkh/vulkan_core.h"
#include "vkh/vulkan_win32.h"
#include <vector>
#include <string>
#include <algorithm>
#include <stdexcept>
#include <cstring>
using namespace std;
#define API extern "C" __declspec(dllexport)
#define CHECK(x) do{auto e_=(x);if(e_!=VK_SUCCESS)throw runtime_error(string(#x)+" = "+to_string(e_));}while(0)
struct Camera{int w,h,sphere,light;float a,b,scale,dpi;};
struct Buffer{VkBuffer handle{};VkDeviceMemory mem{};void* ptr{};size_t size{};};
struct MapGPU{
 VkInstance instance{};VkSurfaceKHR surface{};VkPhysicalDevice physical{};
 VkDevice device{};VkQueue queue{};uint32_t family{};VkSwapchainKHR chain{};
 VkShaderModule shader{};VkPipeline pipeline{};VkPipelineLayout layout{};
 VkDescriptorPool pool{};VkDescriptorSetLayout bindings{};VkDescriptorSet set{};
 VkCommandPool commands{};VkCommandBuffer cmd{};VkSemaphore acquired{};
 VkFence fence{};vector<VkImage> images;vector<VkSemaphore> done;
 Buffer atlas,overlay,output;
 int width{},height{};string name;bool capture{};
 void release(Buffer& b){
  if(b.ptr)vkUnmapMemory(device,b.mem);
  vkDestroyBuffer(device,b.handle,nullptr);vkFreeMemory(device,b.mem,nullptr);b={};
 }
 void allocate(Buffer& b,size_t size,bool cpu){
  if(b.size>=size)return;
  release(b);
  VkBufferCreateInfo info{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};
  info.size=size;info.usage=VK_BUFFER_USAGE_STORAGE_BUFFER_BIT|VK_BUFFER_USAGE_TRANSFER_SRC_BIT;
  CHECK(vkCreateBuffer(device,&info,nullptr,&b.handle));
  VkMemoryRequirements req;vkGetBufferMemoryRequirements(device,b.handle,&req);
  VkPhysicalDeviceMemoryProperties props;vkGetPhysicalDeviceMemoryProperties(physical,&props);
  auto flags=cpu?(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT):VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT;
  uint32_t i=0;
  while(i<props.memoryTypeCount&&(!(req.memoryTypeBits&(1u<<i))||(props.memoryTypes[i].propertyFlags&flags)!=flags))++i;
  if(i==props.memoryTypeCount)throw runtime_error("GPU memory type");
  VkMemoryAllocateInfo mem{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};
  mem.allocationSize=req.size;mem.memoryTypeIndex=i;
  CHECK(vkAllocateMemory(device,&mem,nullptr,&b.mem));
  CHECK(vkBindBufferMemory(device,b.handle,b.mem,0));
  if(cpu)CHECK(vkMapMemory(device,b.mem,0,size,0,&b.ptr));
  b.size=size;
 }
 void init(HWND hwnd,const void* data,size_t bytes,const void* code,size_t len){

  VkInstanceCreateInfo ic{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
  
  CHECK(vkCreateInstance(&ic,nullptr,&instance));



  uint32_t n=0;CHECK(vkEnumeratePhysicalDevices(instance,&n,nullptr));
  vector<VkPhysicalDevice> cards(n);CHECK(vkEnumeratePhysicalDevices(instance,&n,cards.data()));
  int best=0;
  for(auto card:cards){
   VkPhysicalDeviceProperties props;vkGetPhysicalDeviceProperties(card,&props);
   uint32_t count=0;vkGetPhysicalDeviceQueueFamilyProperties(card,&count,nullptr);
   vector<VkQueueFamilyProperties> fs(count);vkGetPhysicalDeviceQueueFamilyProperties(card,&count,fs.data());
   for(uint32_t j=0;j<count;j++){
    VkBool32 can=1;
    int rank=props.deviceType==VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU?3:props.deviceType==VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU?2:1;
    if(can&&(fs[j].queueFlags&VK_QUEUE_COMPUTE_BIT)&&rank>best){
     physical=card;family=j;name=props.deviceName;best=rank;
    }
   }
  }
  if(!physical)throw runtime_error("No Vulkan compute queue");
  float priority=1;
  VkDeviceQueueCreateInfo qc{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
  qc.queueFamilyIndex=family;qc.queueCount=1;qc.pQueuePriorities=&priority;

  VkDeviceCreateInfo dc{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};
  dc.queueCreateInfoCount=1;dc.pQueueCreateInfos=&qc;
  CHECK(vkCreateDevice(physical,&dc,nullptr,&device));vkGetDeviceQueue(device,family,0,&queue);
  allocate(atlas,bytes,true);memcpy(atlas.ptr,data,bytes);
  VkDescriptorSetLayoutBinding list[3]{};
  for(int i=0;i<3;i++)list[i]={(uint32_t)i,VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,1,VK_SHADER_STAGE_COMPUTE_BIT,nullptr};
  VkDescriptorSetLayoutCreateInfo sl{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO};
  sl.bindingCount=3;sl.pBindings=list;CHECK(vkCreateDescriptorSetLayout(device,&sl,nullptr,&bindings));
  VkDescriptorPoolSize size{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,3};
  VkDescriptorPoolCreateInfo dp{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO};
  dp.maxSets=1;dp.poolSizeCount=1;dp.pPoolSizes=&size;CHECK(vkCreateDescriptorPool(device,&dp,nullptr,&pool));
  VkDescriptorSetAllocateInfo ds{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO};
  ds.descriptorPool=pool;ds.descriptorSetCount=1;ds.pSetLayouts=&bindings;CHECK(vkAllocateDescriptorSets(device,&ds,&set));
  VkPushConstantRange pc{VK_SHADER_STAGE_COMPUTE_BIT,0,sizeof(Camera)};
  VkPipelineLayoutCreateInfo l{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};
  l.setLayoutCount=1;l.pSetLayouts=&bindings;l.pushConstantRangeCount=1;l.pPushConstantRanges=&pc;
  CHECK(vkCreatePipelineLayout(device,&l,nullptr,&layout));
  VkShaderModuleCreateInfo sm{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO};
  sm.codeSize=len;sm.pCode=(const uint32_t*)code;CHECK(vkCreateShaderModule(device,&sm,nullptr,&shader));
  VkComputePipelineCreateInfo cp{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO};
  cp.layout=layout;cp.stage.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
  cp.stage.stage=VK_SHADER_STAGE_COMPUTE_BIT;cp.stage.module=shader;cp.stage.pName="main";
  CHECK(vkCreateComputePipelines(device,VK_NULL_HANDLE,1,&cp,nullptr,&pipeline));
  VkCommandPoolCreateInfo ci{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};
  ci.flags=VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;ci.queueFamilyIndex=family;
  CHECK(vkCreateCommandPool(device,&ci,nullptr,&commands));
  VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
  ca.commandPool=commands;ca.commandBufferCount=1;CHECK(vkAllocateCommandBuffers(device,&ca,&cmd));
  VkSemaphoreCreateInfo si{VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO};

  VkFenceCreateInfo fi{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};fi.flags=VK_FENCE_CREATE_SIGNALED_BIT;
  CHECK(vkCreateFence(device,&fi,nullptr,&fence));
 }
 void reset(){

  chain={};width=height=0;
 }
 bool resize(int w,int h){
  CHECK(vkDeviceWaitIdle(device));reset();
  size_t bytes=size_t(w)*h*4;
  allocate(overlay,bytes,true);allocate(output,bytes,true);
  VkDescriptorBufferInfo infos[]={{atlas.handle,0,atlas.size},{overlay.handle,0,bytes},{output.handle,0,bytes}};
  VkWriteDescriptorSet writes[3]{};
  for(int i=0;i<3;i++){
   auto& v=writes[i];v.sType=VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET;v.dstSet=set;v.dstBinding=i;
   v.descriptorCount=1;v.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER;v.pBufferInfo=&infos[i];
  }
  vkUpdateDescriptorSets(device,3,writes,0,nullptr);width=w;height=h;return true;
 }
 int frame(Camera c,const void* data,void* snapshot){
  if(c.w<=0||c.h<=0)return 0;
  if((width!=c.w||height!=c.h)&&!resize(c.w,c.h))return 0;
  CHECK(vkWaitForFences(device,1,&fence,VK_TRUE,2000000000));
  size_t bytes=size_t(width)*height*4;
  memcpy(overlay.ptr,data,bytes);
  CHECK(vkResetCommandBuffer(cmd,0));
  VkCommandBufferBeginInfo start{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
  CHECK(vkBeginCommandBuffer(cmd,&start));
  vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipeline);
  vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,layout,0,1,&set,0,nullptr);
  vkCmdPushConstants(cmd,layout,VK_SHADER_STAGE_COMPUTE_BIT,0,sizeof(c),&c);
  vkCmdDispatch(cmd,(width+15)/16,(height+15)/16,1);
  VkMemoryBarrier barrier{VK_STRUCTURE_TYPE_MEMORY_BARRIER};
  barrier.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT;barrier.dstAccessMask=VK_ACCESS_HOST_READ_BIT;
  vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&barrier,0,nullptr,0,nullptr);
  CHECK(vkEndCommandBuffer(cmd));CHECK(vkResetFences(device,1,&fence));
  VkSubmitInfo submit{VK_STRUCTURE_TYPE_SUBMIT_INFO};submit.commandBufferCount=1;submit.pCommandBuffers=&cmd;
  CHECK(vkQueueSubmit(queue,1,&submit,fence));
  CHECK(vkWaitForFences(device,1,&fence,VK_TRUE,2000000000));
  memcpy(snapshot,output.ptr,bytes);
  return 1;
 }
 ~MapGPU(){
  if(device){
   vkDeviceWaitIdle(device);reset();release(atlas);release(overlay);release(output);
   vkDestroyFence(device,fence,nullptr);vkDestroySemaphore(device,acquired,nullptr);
   vkDestroyCommandPool(device,commands,nullptr);vkDestroyPipeline(device,pipeline,nullptr);
   vkDestroyShaderModule(device,shader,nullptr);vkDestroyPipelineLayout(device,layout,nullptr);
   vkDestroyDescriptorPool(device,pool,nullptr);vkDestroyDescriptorSetLayout(device,bindings,nullptr);
   vkDestroyDevice(device,nullptr);
  }

  if(instance)vkDestroyInstance(instance,nullptr);
 }
};
static MapGPU* gpu;
static string status;
API const char* gpuStatus(){return status.c_str();}
API void gpuStop(){delete gpu;gpu=nullptr;}
API int gpuInit(HWND win,void* map,int size,void* code,int len,int test){
 try{
  gpuStop();gpu=new MapGPU;gpu->capture=test;gpu->init(win,map,size,code,len);status=gpu->name;return 1;
 }catch(const exception& e){status=e.what();gpuStop();return 0;}
}
API int gpuFrame(Camera* c,void* data,void* snapshot){
 try{return gpu->frame(*c,data,snapshot);}catch(const exception& e){status=e.what();return -1;}
}
