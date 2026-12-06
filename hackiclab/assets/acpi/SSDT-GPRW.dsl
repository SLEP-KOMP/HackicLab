/*
 * Исходник SSDT-GPRW.aml (сон/пробуждение ноутбуков).
 *
 * macOS не просыпается, если _PRW устройства возвращает 0x6D (или 0x0D):
 * GPRW подменяет ответ, но в остальных случаях обязан вызвать оригинал.
 * Таблица работает только вместе с ACPI > Patch, который переименовывает
 * _PRW в XPRW (config.plist: Find "_PRW", Replace "XPRW").
 *
 * Имена в External и в вызове обязаны совпадать с Replace: раньше здесь
 * стоял XGPR, а патч делал XPRW — GPRW падал на вызове несуществующего
 * метода (AE_NOT_FOUND), и сон оставался сломанным.
 *
 * Компиляция: iasl -p SSDT-GPRW.aml SSDT-GPRW.dsl
 */
DefinitionBlock ("", "SSDT", 2, "HACK", "GPRW", 0x00000000)
{
    External (XPRW, MethodObj)    // 2 Arguments

    Method (GPRW, 2, NotSerialized)
    {
        If ((0x6D == Arg0))
        {
            Return (Package (0x02)
            {
                0x6D,
                Zero
            })
        }

        If ((0x0D == Arg0))
        {
            Return (Package (0x02)
            {
                0x0D,
                Zero
            })
        }

        Return (XPRW (Arg0, Arg1))
    }
}
