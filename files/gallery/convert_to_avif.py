import os
import sys
from PIL import Image
from pathlib import Path

# 支持的图片格式（除了avif）
SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp', '.gif', '.ico'}

def convert_images_to_avif(target_dir=None):
    # 确定目标目录
    if target_dir:
        current_dir = Path(target_dir)
    else:
        current_dir = Path.cwd()
    
    # 检查目录是否存在
    if not current_dir.exists():
        print(f"错误：目录不存在 - {current_dir}")
        return
    
    if not current_dir.is_dir():
        print(f"错误：路径不是目录 - {current_dir}")
        return
    
    print(f"目标目录: {current_dir}")
    
    # 收集所有需要转换的图片文件（排除avif）
    image_files = []
    for ext in SUPPORTED_EXTENSIONS:
        image_files.extend(current_dir.glob(f'*{ext}'))
        image_files.extend(current_dir.glob(f'*{ext.upper()}'))
    
    # 去重并排序
    image_files = sorted(set(image_files))
    
    if not image_files:
        print("当前目录没有找到需要转换的图片文件")
        return
    
    print(f"找到 {len(image_files)} 个图片文件需要转换")
    print("-" * 50)
    
    # 开始转换
    success_count = 0
    for index, img_path in enumerate(image_files, start=1):
        try:
            # 生成新文件名：001.avif, 002.avif, ...
            new_filename = f"{index:03d}.avif"
            output_path = current_dir / new_filename
            
            # 打开图片并转换
            with Image.open(img_path) as img:
                # 转换RGB模式（AVIF不支持RGBA等模式）
                if img.mode in ('RGBA', 'LA', 'P'):
                    # 创建白色背景
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    # 处理透明通道
                    if img.mode == 'RGBA':
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # 保存为AVIF
                img.save(output_path, format='AVIF', quality=85)
                
            print(f"✓ {index:03d}.avif  (来自: {img_path.name})")
            success_count += 1
            
        except Exception as e:
            print(f"✗ 转换失败 {img_path.name}: {e}")
    
    print("-" * 50)
    print(f"\n转换完成！成功: {success_count}/{len(image_files)} 个文件")
    print(f"输出目录: {current_dir}")

def print_usage():
    print("使用方法:")
    print("  py convert_to_avif.py [文件夹路径]")
    print("  py convert_to_avif.py                    # 转换当前目录")
    print("  py convert_to_avif.py \"E:\\images\\folder\"  # 转换指定目录")
    print("\n示例:")
    print("  py convert_to_avif.py \"E:\\github\\website\\blog-files\\files\\gallery\\douyin-xiaqi\"")

if __name__ == "__main__":
    # 检查是否安装了Pillow库
    try:
        import PIL
    except ImportError:
        print("错误：未安装Pillow库")
        print("请运行: pip install Pillow")
        exit(1)
    
    # 解析命令行参数
    if len(sys.argv) > 1:
        # 检查帮助参数
        if sys.argv[1] in ['-h', '--help', '/?']:
            print_usage()
            exit(0)
        
        # 获取文件夹路径
        folder_path = sys.argv[1]
        convert_images_to_avif(folder_path)
    else:
        # 默认转换当前目录
        convert_images_to_avif()