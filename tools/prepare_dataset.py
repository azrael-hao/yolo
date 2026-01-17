#!/usr/bin/env python
"""
数据集准备工具
将收集的图像组织成YOLO训练格式
"""
import os
import shutil
import random
import yaml
import argparse
from pathlib import Path


class DatasetPreparer:
    """数据集准备器"""
    
    def __init__(self, source_dir, output_dir, train_ratio=0.7, val_ratio=0.15):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        self.test_ratio = 1 - train_ratio - val_ratio
        
        # 创建输出目录结构
        self.create_directory_structure()
    
    def create_directory_structure(self):
        """创建YOLO数据集目录结构"""
        for split in ['train', 'val', 'test']:
            (self.output_dir / 'images' / split).mkdir(parents=True, exist_ok=True)
            (self.output_dir / 'labels' / split).mkdir(parents=True, exist_ok=True)
        
        print(f"✅ 创建目录结构: {self.output_dir}")
    
    def organize_dataset(self):
        """组织数据集"""
        # 获取所有手势类别
        gesture_dirs = [d for d in self.source_dir.glob('images/*') if d.is_dir()]
        
        if not gesture_dirs:
            print(f"❌ 在 {self.source_dir}/images/ 中未找到手势目录")
            return
        
        gesture_names = [d.name for d in gesture_dirs]
        print(f"\n发现 {len(gesture_names)} 个手势类别:")
        for i, name in enumerate(gesture_names):
            print(f"  {i}: {name}")
        
        # 创建类别映射
        class_mapping = {name: i for i, name in enumerate(gesture_names)}
        
        # 处理每个手势
        all_files = []
        for gesture_dir in gesture_dirs:
            gesture_name = gesture_dir.name
            class_id = class_mapping[gesture_name]
            
            # 获取所有图像
            image_files = list(gesture_dir.glob('*.jpg')) + list(gesture_dir.glob('*.png'))
            
            print(f"\n处理手势: {gesture_name} ({len(image_files)} 张图像)")
            
            for img_file in image_files:
                all_files.append({
                    'image': img_file,
                    'gesture': gesture_name,
                    'class_id': class_id
                })
        
        # 打乱数据
        random.shuffle(all_files)
        
        # 划分数据集
        total = len(all_files)
        train_end = int(total * self.train_ratio)
        val_end = train_end + int(total * self.val_ratio)
        
        splits = {
            'train': all_files[:train_end],
            'val': all_files[train_end:val_end],
            'test': all_files[val_end:]
        }
        
        print(f"\n数据集划分:")
        print(f"  训练集: {len(splits['train'])} 张 ({self.train_ratio*100:.0f}%)")
        print(f"  验证集: {len(splits['val'])} 张 ({self.val_ratio*100:.0f}%)")
        print(f"  测试集: {len(splits['test'])} 张 ({self.test_ratio*100:.0f}%)")
        
        # 复制文件
        for split_name, files in splits.items():
            print(f"\n复制{split_name}集...")
            for i, file_info in enumerate(files):
                src_img = file_info['image']
                dst_img = self.output_dir / 'images' / split_name / src_img.name
                
                # 复制图像
                shutil.copy2(src_img, dst_img)
                
                # 创建标签文件（暂时为空，需要后续标注）
                label_file = self.output_dir / 'labels' / split_name / f"{src_img.stem}.txt"
                label_file.touch()
                
                if (i + 1) % 100 == 0:
                    print(f"  已处理: {i+1}/{len(files)}")
        
        # 创建data.yaml
        self.create_data_yaml(gesture_names)
        
        print(f"\n✅ 数据集准备完成！")
        print(f"输出目录: {self.output_dir}")
    
    def create_data_yaml(self, gesture_names):
        """创建YOLO数据集配置文件"""
        data_config = {
            'path': str(self.output_dir.absolute()),
            'train': 'images/train',
            'val': 'images/val',
            'test': 'images/test',
            'nc': len(gesture_names),
            'names': {i: name for i, name in enumerate(gesture_names)},
            'kpt_shape': [17, 3],  # 17个关键点，每个3维(x, y, visibility)
            'flip_idx': [0, 2, 1, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15]
        }
        
        yaml_file = self.output_dir / 'data.yaml'
        with open(yaml_file, 'w', encoding='utf-8') as f:
            yaml.dump(data_config, f, default_flow_style=False, allow_unicode=True)
        
        print(f"\n✅ 创建配置文件: {yaml_file}")
        print(f"\n配置内容:")
        print(f"  类别数: {len(gesture_names)}")
        print(f"  类别名称: {gesture_names}")
    
    def create_readme(self):
        """创建README文件"""
        readme_content = f"""# 手势识别数据集

## 数据集信息

- **创建时间**: {Path.cwd()}
- **数据集路径**: {self.output_dir.absolute()}
- **数据划分**:
  - 训练集: {self.train_ratio*100:.0f}%
  - 验证集: {self.val_ratio*100:.0f}%
  - 测试集: {self.test_ratio*100:.0f}%

## 目录结构

```
{self.output_dir.name}/
├── images/
│   ├── train/          # 训练集图像
│   ├── val/            # 验证集图像
│   └── test/           # 测试集图像
├── labels/
│   ├── train/          # 训练集标签
│   ├── val/            # 验证集标签
│   └── test/           # 测试集标签
├── data.yaml           # 数据集配置文件
└── README.md           # 本文件
```

## 标注格式

标签文件格式（YOLO Pose）:
```
class_id x_center y_center width height kp1_x kp1_y kp1_v kp2_x kp2_y kp2_v ...
```

其中:
- `class_id`: 手势类别ID（从0开始）
- `x_center, y_center, width, height`: 归一化的边界框坐标
- `kpN_x, kpN_y, kpN_v`: 第N个关键点的归一化坐标和可见性

## 下一步

1. **标注数据**: 使用Labelme、CVAT或Roboflow标注图像
2. **训练模型**: 
   ```bash
   python train_gesture_yolo.py
   ```
3. **评估模型**:
   ```bash
   python evaluate_model.py
   ```

## 标注工具推荐

- [Labelme](https://github.com/wkentaro/labelme) - 免费开源
- [CVAT](https://cvat.org/) - 在线协作标注
- [Roboflow](https://roboflow.com/) - 自动标注+数据管理

## 参考

- [Ultralytics YOLO文档](https://docs.ultralytics.com/)
- [COCO关键点格式](https://cocodataset.org/#format-data)
"""
        
        readme_file = self.output_dir / 'README.md'
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"✅ 创建README: {readme_file}")


def main():
    parser = argparse.ArgumentParser(description='准备YOLO训练数据集')
    parser.add_argument('--source', type=str, default='gesture_data',
                       help='源数据目录（默认: gesture_data）')
    parser.add_argument('--output', type=str, default='gesture_dataset',
                       help='输出数据集目录（默认: gesture_dataset）')
    parser.add_argument('--train', type=float, default=0.7,
                       help='训练集比例（默认: 0.7）')
    parser.add_argument('--val', type=float, default=0.15,
                       help='验证集比例（默认: 0.15）')
    parser.add_argument('--seed', type=int, default=42,
                       help='随机种子（默认: 42）')
    
    args = parser.parse_args()
    
    # 设置随机种子
    random.seed(args.seed)
    
    print("="*60)
    print("YOLO数据集准备工具")
    print("="*60)
    
    # 创建准备器
    preparer = DatasetPreparer(
        source_dir=args.source,
        output_dir=args.output,
        train_ratio=args.train,
        val_ratio=args.val
    )
    
    # 组织数据集
    preparer.organize_dataset()
    
    # 创建README
    preparer.create_readme()
    
    print("\n" + "="*60)
    print("✅ 全部完成！")
    print("="*60)
    print(f"\n下一步:")
    print(f"1. 使用标注工具标注图像")
    print(f"2. 将标注文件放入 {args.output}/labels/ 目录")
    print(f"3. 运行训练脚本开始训练")


if __name__ == '__main__':
    main()
