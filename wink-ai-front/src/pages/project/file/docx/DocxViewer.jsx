import cs from './DocxViewer.module.css';
import { useState, useEffect } from 'react';
import { EditorState, ContentState } from 'draft-js';
import { Editor } from 'react-draft-wysiwyg';
import htmlToDraft from 'html-to-draftjs';
import {Document, Packer, Paragraph, TextRun, ImageRun, AlignmentType} from 'docx';
import { saveAs } from 'file-saver';
import * as mammoth from 'mammoth';
import 'react-draft-wysiwyg/dist/react-draft-wysiwyg.css';
import Button from '../../../../components/button/Button';

const DocxViewer = ({file, onUpload, updateState}) => {

    const [docxFile, setDocxFile] = useState(null);
    const [editorState, setEditorState] = useState(EditorState.createEmpty());
    const [fileName, setFileName] = useState('');

    useEffect(
        () => {
            setDocxFile(file);
            handleFileUpload(file)
        },
        [file]
    );

    useEffect(
        () => {
            if (!updateState) return;
            saveToDocx(true);
        },
        [updateState]
    );

    const handleFileUpload = async (file) => {
        const uploadedFile = file;

        if (!uploadedFile) return;

        if (uploadedFile.name) {
            setFileName(uploadedFile.name.replace('.docx', ''));
        } else {
            setFileName("Не удалось загрузить название файла");
        }

        try {
            const arrayBuffer = await uploadedFile.arrayBuffer();

            const result = await mammoth.convertToHtml({ arrayBuffer });
            const html = result.value;

            const contentBlock = htmlToDraft(html);
            const contentState = ContentState.createFromBlockArray(contentBlock.contentBlocks);
            const newEditorState = EditorState.createWithContent(contentState);

            setEditorState(newEditorState);
        } catch (error) {
            console.error('Ошибка загрузки:', error);
            alert('Не удалось загрузить файл');
        }
    };

    const saveToDocx = async (onlyUpload) => {
        try {
            const contentState = editorState.getCurrentContent();
            const blocks = contentState.getBlocksAsArray();

            const docChildren = [];

            for (const block of blocks) {
                const blockType = block.getType();
                const text = block.getText();

                if (blockType === 'atomic') {
                    const entityKey = block.getEntityAt(0);
                    if (entityKey) {
                        const entity = contentState.getEntity(entityKey);
                        const entityType = entity.getType();

                        if (entityType === 'IMAGE') {
                            const { src } = entity.getData();
                            docChildren.push(processImage(src));
                            continue;
                        }
                    }
                }

                if (text.trim() === '') continue;

                const paragraph = createTextParagraph(block, text, blockType, blocks);
                if (paragraph) {
                    docChildren.push(Promise.resolve(paragraph));
                }
            }

            const resolvedChildren = await Promise.all(docChildren);

            const doc = new Document({
                sections: [{
                    properties: {},
                    children: resolvedChildren.filter(child => child !== null),
                }],
            });

            const blob = await Packer.toBlob(doc);
            const saveFileName = `edited_${fileName}.docx`;

            if (onlyUpload) {
                onUpload(saveFileName, blob);
            } else {
                saveAs(blob, saveFileName);
            }

        } catch (error) {
            console.error('Ошибка сохранения:', error);
        }
    };

    const processImage = async (src) => {
        try {
            if (src.startsWith('data:image')) {
                const base64Data = src.split(',')[1];
                const binaryString = atob(base64Data);
                const bytes = new Uint8Array(binaryString.length);

                for (let i = 0; i < binaryString.length; i++) {
                    bytes[i] = binaryString.charCodeAt(i);
                }

                return new Paragraph({
                    children: [
                        new ImageRun({
                            data: bytes,
                            transformation: {
                                width: 300,
                                height: 200,
                            },
                        })
                    ],
                    alignment: AlignmentType.CENTER,
                });
            }
            else {
                const response = await fetch(src);
                if (!response.ok) throw new Error('Ошибка загрузки изображения');

                const arrayBuffer = await response.arrayBuffer();
                const uint8Array = new Uint8Array(arrayBuffer);

                return new Paragraph({
                    children: [
                        new ImageRun({
                            data: uint8Array,
                            transformation: {
                                width: 300,
                                height: 200,
                            },
                        })
                    ],
                    alignment: AlignmentType.CENTER,
                });
            }
        } catch (error) {
            console.error('Ошибка обработки изображения:', error, src);
            return null;
        }
    };

    const createTextParagraph = (block, text, blockType, allBlocks) => {
        const characterList = block.getCharacterList();

        const firstCharStyles = characterList.get(0)?.getStyle() || new Set();
        const isBold = firstCharStyles.has('BOLD');
        const isItalic = firstCharStyles.has('ITALIC');
        const isUnderline = firstCharStyles.has('UNDERLINE');

        let fontSize = 24;
        let isHeader = false;

        switch(blockType) {
            case 'header-one':
                fontSize = 32;
                isHeader = true;
                break;
            case 'header-two':
                fontSize = 28;
                isHeader = true;
                break;
            case 'header-three':
                fontSize = 26;
                isHeader = true;
                break;
            case 'unordered-list-item':
                text = `• ${text}`;
                break;
            case 'ordered-list-item':
                const listBlocks = allBlocks.filter(b =>
                    b.getType() === 'ordered-list-item' ||
                    b.getType() === 'unordered-list-item'
                );
                const currentIndex = listBlocks.indexOf(block);
                text = `${currentIndex + 1}. ${text}`;
                break;
            case 'blockquote':
                return new Paragraph({
                    children: [
                        new TextRun({
                            text: text,
                            italics: true,
                            size: 24,
                        })
                    ],
                    indent: { left: 400 },
                });
        }

        return new Paragraph({
            children: [
                new TextRun({
                    text: text,
                    bold: isBold || isHeader,
                    italics: isItalic,
                    underline: isUnderline ? {} : undefined,
                    size: fontSize,
                })
            ],
        });
    };

    return (
        <div className={cs.reviewer}>
            <div className={cs.toolbar}>
                {docxFile && (
                    <>
                        <Button onClick={() => saveToDocx(false)}
                                text="Сохранить DOCX" />
                        <span>Файл: {fileName}.docx</span>
                    </>
                )}
            </div>
            <div className={cs.editorContainer}>
                <Editor editorState={editorState}
                        onEditorStateChange={setEditorState}
                        toolbar={{
                            options: ['inline', 'blockType', 'list', 'textAlign', 'link'],
                            inline: {
                                options: ['bold', 'italic', 'underline', 'strikethrough']
                            },
                            blockType: {
                                options: ['Normal', 'H1', 'H2', 'H3', 'Blockquote']
                            },
                            list: {
                                options: ['unordered', 'ordered']
                            },
                        }}
                        wrapperStyle={{
                            height: '100%',
                            width: '100%',
                            display: 'flex',
                            flexDirection: 'column'
                        }}
                        editorStyle={{
                            flex: 1,
                            minHeight: 0,
                            overflow: 'auto',
                            padding: '5px'
                        }}
                        toolbarStyle={{
                            flexShrink: 0,
                            marginBottom: 0
                        }} />
            </div>
        </div>
    );
};

export default DocxViewer;