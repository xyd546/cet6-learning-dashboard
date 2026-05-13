#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CET-6 总控学习驾驶舱 v0.2 - 构建脚本
1. 扫描现有List HTML文件
2. 复制到lists目录（如果不存在）
3. 注入返回按钮（如果未注入）
4. 生成完整manifest（含allEntries）
"""

import os
import re
import json
import shutil
import datetime
from pathlib import Path

# 工作目录配置
WORK_DIR = Path(r"c:\Users\Yande\Desktop\英语学习网页文件")
PORTAL_DIR = WORK_DIR / "05_总控学习驾驶舱"
LISTS_DIR = PORTAL_DIR / "lists"
DATA_DIR = PORTAL_DIR / "data"

# 确保目录存在
LISTS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# 返回按钮CSS和HTML
BACK_BUTTON_CSS = """
.back-to-portal{position:fixed;top:18px;right:18px;z-index:99999;padding:12px 20px;border-radius:999px;background:linear-gradient(135deg,rgba(10,40,30,.98),rgba(6,19,14,.98));border:1px solid rgba(156,255,210,.24);color:#9cffcf;font-size:14px;font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,.4);text-decoration:none;transition:all .2s}
.back-to-portal:hover{background:linear-gradient(135deg,rgba(20,60,50,.98),rgba(10,35,28,.98));border-color:rgba(156,255,210,.4);transform:translateY(-2px)}
"""

BACK_BUTTON_HTML = '<a href="../index.html" class="back-to-portal">← 返回总控</a>'

def find_source_lists():
    """查找List HTML源文件"""
    # 优先从门户目录内查找（如果已有复制版）
    portal_lists = list(PORTAL_DIR.glob("cet6_wordlist*.html"))
    if portal_lists:
        print(f"   发现门户内已有 {len(portal_lists)} 个List文件")
        return portal_lists
    
    # 否则从上级目录查找
    source_files = []
    for f in WORK_DIR.glob("cet6_wordlist*.html"):
        if f.is_file():
            source_files.append(f)
    
    # 也检查上级目录的lists子目录
    parent_lists = WORK_DIR / "lists"
    if parent_lists.exists():
        for f in parent_lists.glob("cet6_wordlist*.html"):
            if f.is_file() and f not in source_files:
                source_files.append(f)
    
    source_files.sort(key=lambda x: x.name)
    return source_files

def extract_list_number(filename):
    """从文件名提取List编号"""
    match = re.search(r'wordlist(\d+)', filename, re.IGNORECASE)
    if match:
        return int(match.group(1))
    match = re.search(r'[Ll]ist(\d+)', filename)
    if match:
        return int(match.group(1))
    return None

def extract_app_data(html_path):
    """从HTML文件中提取APP_DATA"""
    try:
        with open(html_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找 const APP_DATA = {...}
        app_data_match = re.search(r'const\s+APP_DATA\s*=\s*(\{[\s\S]*?\});?\s*$', content, re.MULTILINE)
        if not app_data_match:
            app_data_match = re.search(r'APP_DATA\s*=\s*(\{[\s\S]*?\});', content)
        
        if not app_data_match:
            return None, "未找到APP_DATA定义"
        
        json_str = app_data_match.group(1)
        # 清理
        json_str = re.sub(r'//.*$', '', json_str, flags=re.MULTILINE)
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        
        try:
            app_data = json.loads(json_str)
            return app_data, None
        except json.JSONDecodeError as e:
            return None, f"JSON解析失败: {str(e)}"
    except Exception as e:
        return None, f"读取文件失败: {str(e)}"

def normalize_entry(e):
    """规范化词条，确保所有字段有值"""
    return {
        'word': str(e.get('word', '')),
        'pos': str(e.get('pos', '')),
        'zh': str(e.get('zh', '')),
        'theme': str(e.get('theme', '')),
        'phrase': str(e.get('phrase', '')),
        'phraseZh': str(e.get('phraseZh', '')),
        'sentence': str(e.get('sentence', '')),
        'sentenceZh': str(e.get('sentenceZh', '')),
        'sourcePage': str(e.get('sourcePage', ''))
    }

def needs_back_button(content):
    """检查是否需要注入返回按钮"""
    return 'back-to-portal' not in content

def copy_and_inject_back_button(src_path, dest_path):
    """复制List并注入返回按钮"""
    with open(src_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已有返回按钮
    if not needs_back_button(content):
        # 直接复制
        with open(dest_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return 'copied'
    
    # 注入CSS到<style>标签开头
    if '</style>' in content:
        content = content.replace('</style>', BACK_BUTTON_CSS + '</style>')
    else:
        content += '<style>' + BACK_BUTTON_CSS + '</style>'
    
    # 注入按钮HTML到<body>标签后
    if '<body>' in content:
        content = content.replace('<body>', '<body>' + BACK_BUTTON_HTML)
    else:
        content = '<body>' + BACK_BUTTON_HTML + content
    
    with open(dest_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return 'injected'

def process_lists(source_files):
    """处理所有List文件"""
    manifest = {
        'version': 'v0.2',
        'generatedAt': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'summary': {
            'listCount': 0,
            'totalWords': 0
        },
        'lists': [],
        'allEntries': [],
        'errors': []
    }
    
    seen_lists = {}
    injected_count = 0
    copied_count = 0
    
    for src_path in source_files:
        filename = src_path.name
        
        # 提取List编号
        list_number = extract_list_number(filename)
        if list_number is None:
            manifest['errors'].append({'file': filename, 'error': '无法提取List编号'})
            print(f"  ⚠ 跳过: {filename} - 无法提取List编号")
            continue
        
        list_id = f"List{list_number}"
        
        # 检测重复
        if list_number in seen_lists:
            manifest['errors'].append({'file': filename, 'error': f'重复List编号: {list_number}'})
            print(f"  ⚠ 跳过: {filename} - List{list_number}已存在")
            continue
        
        # 提取APP_DATA
        app_data, error = extract_app_data(src_path)
        if error:
            manifest['errors'].append({'file': filename, 'error': error})
            print(f"  ⚠ 解析失败: {filename} - {error}")
            continue
        
        # 提取storageKey
        storage_key = app_data.get('storageKey', app_data.get('storage_key', f'cet6_list{list_number}_state_v4_2'))
        
        # 提取词条
        entries = app_data.get('entries', [])
        normalized_entries = [normalize_entry(e) for e in entries]
        
        # 构建allEntries
        for e in normalized_entries:
            manifest['allEntries'].append({
                'uid': f"{list_id}::{e['word']}",
                'listId': list_id,
                'listNo': list_number,
                'word': e['word'],
                'pos': e['pos'],
                'zh': e['zh'],
                'theme': e['theme'],
                'phrase': e['phrase'],
                'phraseZh': e['phraseZh'],
                'sentence': e['sentence'],
                'sentenceZh': e['sentenceZh'],
                'sourcePage': e['sourcePage'],
                'relativePath': f"./lists/{filename}",
                'storageKey': storage_key
            })
        
        # 获取首尾词
        first_word = normalized_entries[0]['word'] if normalized_entries else ''
        last_word = normalized_entries[-1]['word'] if normalized_entries else ''
        
        # 提取themes
        themes = sorted(set(e['theme'] for e in normalized_entries if e['theme']))
        
        # 构建list记录（不含entries详情）
        list_record = {
            'listId': list_id,
            'listNo': list_number,
            'title': f"List{list_number}",
            'filename': filename,
            'relativePath': f"./lists/{filename}",
            'storageKey': storage_key,
            'wordCount': len(normalized_entries),
            'firstWord': first_word,
            'lastWord': last_word,
            'themes': themes
        }
        
        manifest['lists'].append(list_record)
        manifest['summary']['totalWords'] += len(normalized_entries)
        seen_lists[list_number] = filename
        
        # 复制并注入返回按钮
        dest_path = LISTS_DIR / filename
        result = copy_and_inject_back_button(src_path, dest_path)
        if result == 'injected':
            injected_count += 1
            print(f"  ✓ {filename} -> lists/ (已注入返回按钮)")
        else:
            copied_count += 1
            print(f"  ✓ {filename} -> lists/")
    
    # 排序
    manifest['lists'].sort(key=lambda x: x['listNo'])
    manifest['summary']['listCount'] = len(manifest['lists'])
    
    return manifest, injected_count, copied_count

def save_manifest(manifest):
    """保存manifest文件"""
    # JSON版本
    json_path = DATA_DIR / "cet6_manifest.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    # JS版本
    js_path = DATA_DIR / "cet6_manifest.js"
    js_content = f"window.CET6_MANIFEST = {json.dumps(manifest, ensure_ascii=False, indent=2)};"
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js_content)
    
    return json_path, js_path

def main():
    print("=" * 60)
    print("CET-6 总控学习驾驶舱 v0.2 - 构建脚本")
    print("=" * 60)
    
    # 查找源文件
    print("\n📂 扫描List HTML文件...")
    source_files = find_source_lists()
    print(f"   发现 {len(source_files)} 个候选文件")
    
    if not source_files:
        print("   ⚠ 未找到任何List文件!")
        print("   请确保 cet6_wordlist*.html 文件存在于:")
        print(f"   - {WORK_DIR}/")
        print(f"   - 或 {PORTAL_DIR}/")
        return None
    
    # 处理
    print("\n🔧 处理List文件...")
    manifest, injected, copied = process_lists(source_files)
    
    # 保存
    print("\n💾 保存manifest文件...")
    json_path, js_path = save_manifest(manifest)
    print(f"   ✓ cet6_manifest.json ({len(manifest['allEntries'])}条词条)")
    print(f"   ✓ cet6_manifest.js")
    
    # 报告
    print("\n" + "=" * 60)
    print("📊 构建报告")
    print("=" * 60)
    print(f"   扫描文件数: {len(source_files)}")
    print(f"   成功处理: {manifest['summary']['listCount']}")
    print(f"   总词数: {manifest['summary']['totalWords']}")
    print(f"   复制文件: {copied}")
    print(f"   注入按钮: {injected}")
    print(f"   失败文件: {len(manifest['errors'])}")
    
    if manifest['lists']:
        nums = sorted([l['listNo'] for l in manifest['lists']])
        print(f"   List范围: List{min(nums)}-List{max(nums)}")
    
    lists_count = len(list(LISTS_DIR.glob('*.html')))
    print(f"\n   lists/ 目录: {lists_count} 个文件")
    
    print(f"\n   输出文件:")
    print(f"     {PORTAL_DIR / 'index.html'}")
    print(f"     {json_path}")
    print(f"     {js_path}")
    
    if manifest['errors']:
        print("\n   错误列表:")
        for err in manifest['errors']:
            print(f"     - {err['file']}: {err['error']}")
    
    print("\n" + "=" * 60)
    print("构建完成!")
    print("=" * 60)
    
    return manifest

if __name__ == '__main__':
    main()
