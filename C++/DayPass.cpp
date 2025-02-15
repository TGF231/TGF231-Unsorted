#define UNICODE
#define _UNICODE
#define _WIN32_IE 0x0500
#include <windows.h>
#include <shellapi.h>
#include <cstdio>
#include <cstring>
#include <string>
#include "resource.h"

#define WM_TRAYICON (WM_USER + 1)
#define ID_MENU_STARTUP 2001
#define ID_MENU_EXIT 2002

NOTIFYICONDATAW nid = {0};

// Função para converter UTF-8 para UTF-16
std::wstring utf8_to_utf16(const std::string &utf8)
{
    if (utf8.empty())
        return L"";
    int wsize = MultiByteToWideChar(CP_UTF8, 0, utf8.c_str(), -1, nullptr, 0);
    if (wsize == 0)
        return L"";
    std::wstring utf16(wsize, 0);
    MultiByteToWideChar(CP_UTF8, 0, utf8.c_str(), -1, &utf16[0], wsize);
    return utf16;
}

// Função para adicionar/remover da inicialização
void toggleStartup(BOOL enable)
{
    const std::wstring registryPath = L"Software\\Microsoft\\Windows\\CurrentVersion\\Run";
    HKEY hKey;
    if (RegOpenKeyW(HKEY_CURRENT_USER, registryPath.c_str(), &hKey) == ERROR_SUCCESS)
    {
        if (enable)
        {
            wchar_t exePath[MAX_PATH];
            GetModuleFileNameW(NULL, exePath, MAX_PATH);
            RegSetValueExW(hKey, L"DayPass", 0, REG_SZ,
                           reinterpret_cast<const BYTE *>(exePath),
                           (wcslen(exePath) + 1) * sizeof(wchar_t));
        }
        else
        {
            RegDeleteValueW(hKey, L"DayPass");
        }
        RegCloseKey(hKey);
    }
}

// Função para exibir o menu de contexto
void ShowContextMenu(HWND hwnd)
{
    POINT p;
    GetCursorPos(&p);

    HMENU hMenu = CreatePopupMenu();
    AppendMenuW(hMenu, MF_STRING, ID_MENU_STARTUP,
                utf8_to_utf16("Adicionar à inicialização do Windows").c_str());
    AppendMenuW(hMenu, MF_STRING, ID_MENU_EXIT,
                utf8_to_utf16("Fechar").c_str());

    SetForegroundWindow(hwnd);
    int cmd = TrackPopupMenu(hMenu, TPM_RETURNCMD | TPM_NONOTIFY, p.x, p.y, 0, hwnd, NULL);
    DestroyMenu(hMenu);

    if (cmd == ID_MENU_STARTUP)
    {
        toggleStartup(TRUE);
        MessageBoxW(hwnd,
                    utf8_to_utf16("Adicionado à inicialização!").c_str(),
                    utf8_to_utf16("Info").c_str(),
                    MB_OK | MB_ICONINFORMATION);
    }
    else if (cmd == ID_MENU_EXIT)
    {
        PostMessage(hwnd, WM_CLOSE, 0, 0);
    }
}

// Callback da janela
LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
    switch (msg)
    {
    case WM_CREATE:
    {
        nid.cbSize = sizeof(NOTIFYICONDATAW);
        nid.hWnd = hwnd;
        nid.uID = 1;
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP;
        nid.uCallbackMessage = WM_TRAYICON;
        nid.hIcon = LoadIconW(GetModuleHandle(NULL),
                              MAKEINTRESOURCEW(IDI_MYICON));
        wcsncpy(nid.szTip,
                utf8_to_utf16("Senha do Dia").c_str(),
                sizeof(nid.szTip) / sizeof(wchar_t) - 1);
        Shell_NotifyIconW(NIM_ADD, &nid);
        break;
    }

    case WM_TRAYICON:
        if (lParam == WM_RBUTTONUP)
        {
            ShowContextMenu(hwnd);
        }
        else if (lParam == WM_LBUTTONUP)
        {
            // Obter data atual e calcular senha
            SYSTEMTIME st;
            GetLocalTime(&st);
            int password = (30676 * st.wMonth * st.wDay) + st.wYear;

            // Copiar para área de transferência
            wchar_t buffer[64];
            swprintf(buffer, 64, L"%d", password);

            if (OpenClipboard(hwnd))
            {
                EmptyClipboard();
                HGLOBAL hMem = GlobalAlloc(GMEM_MOVEABLE, (wcslen(buffer) + 1) * sizeof(wchar_t));
                if (hMem)
                {
                    wchar_t *pMem = static_cast<wchar_t *>(GlobalLock(hMem));
                    wcscpy(pMem, buffer);
                    GlobalUnlock(hMem);
                    SetClipboardData(CF_UNICODETEXT, hMem);
                }
                CloseClipboard();
            }
        }
        break;

    case WM_DESTROY:
        Shell_NotifyIconW(NIM_DELETE, &nid);
        PostQuitMessage(0);
        break;

    default:
        return DefWindowProcW(hwnd, msg, wParam, lParam);
    }
    return 0;
}

int WINAPI wWinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, PWSTR pCmdLine, int nCmdShow)
{
    HANDLE hMutex = CreateMutexW(NULL, TRUE, L"MeuAppUnicoMutex");
    if (GetLastError() == ERROR_ALREADY_EXISTS)
    {
        MessageBoxW(NULL,
                    utf8_to_utf16("O aplicativo já está em execução!").c_str(),
                    utf8_to_utf16("Aviso").c_str(),
                    MB_OK | MB_ICONWARNING);
        return 0;
    }

    WNDCLASSEXW wc = {0};
    wc.cbSize = sizeof(WNDCLASSEXW);
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = L"TrayAppClass";
    RegisterClassExW(&wc);

    HWND hwnd = CreateWindowExW(0, L"TrayAppClass",
                                utf8_to_utf16("Senha do Dia").c_str(),
                                0, 0, 0, 0, 0, HWND_MESSAGE, NULL, hInstance, NULL);
    if (!hwnd)
        return 0;

    MSG msg;
    while (GetMessageW(&msg, NULL, 0, 0))
    {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }

    return static_cast<int>(msg.wParam);
}