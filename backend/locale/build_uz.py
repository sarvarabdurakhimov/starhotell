"""Uzbek translations for the messages Django REST framework, SimpleJWT and Django's password
validators send to users (none of them ship a complete Uzbek catalog). Django picks these up
through LOCALE_PATHS because LANGUAGE_CODE is 'uz'.

After editing the dictionary run:  python locale/build_uz.py   (writes django.po and django.mo)."""
import pathlib
import struct

T = {
    # --- rest_framework: authentication / exceptions
    'Invalid basic header. No credentials provided.': "Avtorizatsiya sarlavhasi noto'g'ri: ma'lumot berilmagan.",
    'Invalid token header. No credentials provided.': "Token sarlavhasi noto'g'ri: ma'lumot berilmagan.",
    'Invalid basic header. Credentials string should not contain spaces.':
        "Avtorizatsiya sarlavhasi noto'g'ri: unda bo'sh joy bo'lmasligi kerak.",
    'Invalid basic header. Credentials not correctly base64 encoded.': "Avtorizatsiya sarlavhasi noto'g'ri kodlangan.",
    'Invalid username/password.': "Login yoki parol noto'g'ri.",
    'User inactive or deleted.': "Foydalanuvchi o'chirilgan yoki faol emas.",
    'Invalid token header. Token string should not contain spaces.': "Token noto'g'ri: unda bo'sh joy bo'lmasligi kerak.",
    'Invalid token header. Token string should not contain invalid characters.':
        "Token noto'g'ri: unda ruxsat etilmagan belgilar bor.",
    'Invalid token.': "Token noto'g'ri.",
    'A server error occurred.': "Serverda xatolik yuz berdi.",
    'Invalid input.': "Kiritilgan ma'lumot noto'g'ri.",
    'Malformed request.': "So'rov noto'g'ri tuzilgan.",
    'Incorrect authentication credentials.': "Kirish ma'lumotlari noto'g'ri.",
    'Authentication credentials were not provided.': "Avval tizimga kiring.",
    'You do not have permission to perform this action.': "Bu amalni bajarishga ruxsatingiz yo'q.",
    'Not found.': "Topilmadi.",
    'Method "{method}" not allowed.': "\"{method}\" usuli ruxsat etilmagan.",
    'Could not satisfy the request Accept header.': "So'ralgan javob formatini berib bo'lmaydi.",
    'Unsupported media type "{media_type}" in request.': "So'rovdagi \"{media_type}\" formati qo'llab-quvvatlanmaydi.",
    'Request was throttled.': "So'rovlar juda ko'p.",
    # DRF translates these two separately (lazy _()), then formats them: not a plural pair.
    'Expected available in {wait} second.': "{wait} soniyadan keyin qayta urinib ko'ring.",
    'Expected available in {wait} seconds.': "{wait} soniyadan keyin qayta urinib ko'ring.",
    # --- rest_framework: fields
    'More than {count} items...': "{count} tadan ortiq...",
    'This field is required.': "Bu maydonni to'ldiring.",
    'This field may not be null.': "Bu maydon bo'sh bo'lmasligi kerak.",
    'Must be a valid boolean.': "Ha yoki yo'q qiymati bo'lishi kerak.",
    'Not a valid string.': "Matn noto'g'ri.",
    'This field may not be blank.': "Bu maydonni to'ldiring.",
    'Ensure this field has no more than {max_length} characters.': "Ko'pi bilan {max_length} ta belgi yozing.",
    'Ensure this field has at least {min_length} characters.': "Kamida {min_length} ta belgi yozing.",
    'Enter a valid email address.': "Elektron pochta manzilini to'g'ri kiriting.",
    'This value does not match the required pattern.': "Qiymat talab qilingan ko'rinishda emas.",
    'Enter a valid "slug" consisting of letters, numbers, underscores or hyphens.':
        "Faqat harf, raqam, pastki chiziq yoki chiziqchadan iborat qiymat kiriting.",
    'Enter a valid "slug" consisting of Unicode letters, numbers, underscores, or hyphens.':
        "Faqat harf, raqam, pastki chiziq yoki chiziqchadan iborat qiymat kiriting.",
    'Enter a valid URL.': "To'g'ri havola kiriting.",
    'Must be a valid UUID.': "Identifikator noto'g'ri.",
    'Enter a valid IPv4 or IPv6 address.': "To'g'ri IP manzil kiriting.",
    'A valid integer is required.': "Butun son kiriting.",
    'Ensure this value is less than or equal to {max_value}.': "Qiymat {max_value} dan katta bo'lmasligi kerak.",
    'Ensure this value is greater than or equal to {min_value}.': "Qiymat {min_value} dan kichik bo'lmasligi kerak.",
    'String value too large.': "Matn juda uzun.",
    'A valid number is required.': "Son kiriting.",
    'Integer value too large to convert to float': "Son juda katta.",
    'Ensure that there are no more than {max_digits} digits in total.': "Jami {max_digits} ta raqamdan oshmasin.",
    'Ensure that there are no more than {max_decimal_places} decimal places.':
        "Verguldan keyin {max_decimal_places} ta raqamdan oshmasin.",
    'Ensure that there are no more than {max_whole_digits} digits before the decimal point.':
        "Verguldan oldin {max_whole_digits} ta raqamdan oshmasin.",
    'Datetime has wrong format. Use one of these formats instead: {format}.':
        "Sana va vaqt noto'g'ri yozilgan. Shu ko'rinishlardan birida yozing: {format}.",
    'Expected a datetime but got a date.': "Sana bilan birga vaqtni ham kiriting.",
    'Invalid datetime for the timezone "{timezone}".': "\"{timezone}\" vaqt mintaqasi uchun sana va vaqt noto'g'ri.",
    'Datetime value out of range.': "Sana va vaqt ruxsat etilgan oraliqdan tashqarida.",
    'Date has wrong format. Use one of these formats instead: {format}.':
        "Sana noto'g'ri yozilgan. Shu ko'rinishlardan birida yozing: {format}.",
    'Expected a date but got a datetime.': "Faqat sanani kiriting, vaqtsiz.",
    'Time has wrong format. Use one of these formats instead: {format}.':
        "Vaqt noto'g'ri yozilgan. Shu ko'rinishlardan birida yozing: {format}.",
    'Duration has wrong format. Use one of these formats instead: {format}.':
        "Davomiylik noto'g'ri yozilgan. Shu ko'rinishlardan birida yozing: {format}.",
    'The number of days must be between {min_days} and {max_days}.':
        "Kunlar soni {min_days} va {max_days} orasida bo'lishi kerak.",
    '"{input}" is not a valid choice.': "\"{input}\" qiymatini tanlab bo'lmaydi.",
    'Expected a list of items but got type "{input_type}".': "Ro'yxat kutilgan edi, \"{input_type}\" keldi.",
    'This selection may not be empty.': "Kamida bittasini tanlang.",
    '"{input}" is not a valid path choice.': "\"{input}\" yo'lini tanlab bo'lmaydi.",
    'No file was submitted.': "Fayl yuborilmadi.",
    'The submitted data was not a file. Check the encoding type on the form.': "Yuborilgan narsa fayl emas.",
    'No filename could be determined.': "Fayl nomini aniqlab bo'lmadi.",
    'The submitted file is empty.': "Yuborilgan fayl bo'sh.",
    'Ensure this filename has at most {max_length} characters (it has {length}).':
        "Fayl nomi {max_length} ta belgidan oshmasin (hozir {length} ta).",
    'Upload a valid image. The file you uploaded was either not an image or a corrupted image.':
        "Rasm yuklang. Yuklangan fayl rasm emas yoki buzilgan.",
    'This list may not be empty.': "Ro'yxat bo'sh bo'lmasligi kerak.",
    'Ensure this field has at least {min_length} elements.': "Kamida {min_length} ta element bo'lsin.",
    'Ensure this field has no more than {max_length} elements.': "Ko'pi bilan {max_length} ta element bo'lsin.",
    'Expected a dictionary of items but got type "{input_type}".': "Lug'at kutilgan edi, \"{input_type}\" keldi.",
    'This dictionary may not be empty.': "Bu maydon bo'sh bo'lmasligi kerak.",
    'Value must be valid JSON.': "Qiymat to'g'ri JSON bo'lishi kerak.",
    # --- rest_framework: filters / pagination / relations / serializers / validators
    'Search': "Qidiruv",
    'A search term.': "Qidiruv so'zi.",
    'Ordering': "Tartiblash",
    'Which field to use when ordering the results.': "Natijalar qaysi maydon bo'yicha tartiblanadi.",
    'ascending': "o'sish bo'yicha",
    'descending': "kamayish bo'yicha",
    'A page number within the paginated result set.': "Sahifa raqami.",
    'Number of results to return per page.': "Bir sahifadagi natijalar soni.",
    'Invalid page.': "Bunday sahifa yo'q.",
    'The initial index from which to return the results.': "Natijalar qaysi tartib raqamidan boshlanadi.",
    'The pagination cursor value.': "Sahifalash kursori.",
    'Invalid cursor': "Kursor noto'g'ri",
    'Invalid pk "{pk_value}" - object does not exist.': "\"{pk_value}\" raqamli yozuv topilmadi.",
    'Incorrect type. Expected pk value, received {data_type}.': "Noto'g'ri tur: raqam kutilgan edi, {data_type} keldi.",
    'Invalid hyperlink - No URL match.': "Havola noto'g'ri: mos manzil yo'q.",
    'Invalid hyperlink - Incorrect URL match.': "Havola noto'g'ri: manzil mos emas.",
    'Invalid hyperlink - Object does not exist.': "Havola noto'g'ri: yozuv topilmadi.",
    'Incorrect type. Expected URL string, received {data_type}.': "Noto'g'ri tur: havola kutilgan edi, {data_type} keldi.",
    'Object with {slug_name}={value} does not exist.': "{slug_name}={value} bo'lgan yozuv topilmadi.",
    'Invalid value.': "Qiymat noto'g'ri.",
    'Invalid data. Expected a dictionary, but got {datatype}.': "Ma'lumot noto'g'ri: lug'at kutilgan edi, {datatype} keldi.",
    'This field must be unique.': "Bu qiymat allaqachon band.",
    'The fields {field_names} must make a unique set.': "{field_names} maydonlari birgalikda takrorlanmasligi kerak.",
    'Surrogate characters are not allowed: U+{code_point:X}.': "Ruxsat etilmagan belgi: U+{code_point:X}.",
    'This field must be unique for the "{date_field}" date.': "Bu qiymat \"{date_field}\" sanasi uchun takrorlanmasligi kerak.",
    'This field must be unique for the "{date_field}" month.': "Bu qiymat \"{date_field}\" oyi uchun takrorlanmasligi kerak.",
    'This field must be unique for the "{date_field}" year.': "Bu qiymat \"{date_field}\" yili uchun takrorlanmasligi kerak.",
    'Invalid version in "Accept" header.': "So'rovdagi API versiyasi noto'g'ri.",
    'Invalid version in URL path.': "Manzildagi API versiyasi noto'g'ri.",
    'Invalid version in URL path. Does not match any version namespace.': "Manzildagi API versiyasi noto'g'ri.",
    'Invalid version in hostname.': "Manzildagi API versiyasi noto'g'ri.",
    'Invalid version in query parameter.': "So'rovdagi API versiyasi noto'g'ri.",
    'Must include "username" and "password".': "Login va parolni kiriting.",
    'Unable to log in with provided credentials.': "Bu ma'lumotlar bilan kirib bo'lmadi.",
    # --- SimpleJWT
    'Authorization header must contain two space-delimited values': "Avtorizatsiya sarlavhasi noto'g'ri.",
    'Given token not valid for any token type': "Sessiya yaroqsiz. Qaytadan kiring.",
    'User is inactive': "Foydalanuvchi faol emas.",
    'Token contained no recognizable user identification': "Sessiya yaroqsiz. Qaytadan kiring.",
    'User not found': "Foydalanuvchi topilmadi.",
    "The user's password has been changed.": "Parol o'zgartirilgan. Qaytadan kiring.",
    'Token is invalid or expired': "Sessiya tugagan. Qaytadan kiring.",
    'No active account found with the given credentials': "Bu ma'lumotlar bilan faol akkaunt topilmadi.",
    'Token has no id': "Sessiya yaroqsiz. Qaytadan kiring.",
    'Token has wrong type': "Sessiya yaroqsiz. Qaytadan kiring.",
    'Token has no type': "Sessiya yaroqsiz. Qaytadan kiring.",
    "Token '{}' claim has expired": "Sessiya tugagan. Qaytadan kiring.",
    'Token is blacklisted': "Sessiya yopilgan. Qaytadan kiring.",
    "Token has no '{}' claim": "Sessiya yaroqsiz. Qaytadan kiring.",
    # --- Django password validators (Django's own Uzbek catalog leaves these in English)
    'The password is too similar to the %(verbose_name)s.': "Parol sizning boshqa ma'lumotlaringizga juda o'xshash.",
    'Your password can\u2019t be too similar to your other personal information.':
        "Parol sizning boshqa ma'lumotlaringizga o'xshamasligi kerak.",
    'This password is too common.': "Bu parol juda oddiy.",
    'Your password can\u2019t be a commonly used password.': "Keng tarqalgan paroldan foydalanmang.",
    'This password is entirely numeric.': "Parol faqat raqamlardan iborat.",
    'Your password can\u2019t be entirely numeric.': "Parol faqat raqamlardan iborat bo'lmasligi kerak.",
    ('This password is too short. It must contain at least %d character.',
     'This password is too short. It must contain at least %d characters.'):
        "Parol juda qisqa. Kamida %d ta belgi bo'lsin.",
    ('Your password must contain at least %(min_length)d character.',
     'Your password must contain at least %(min_length)d characters.'):
        "Parolda kamida %(min_length)d ta belgi bo'lsin.",
    'Enter a valid domain name.': "To'g'ri domen nomini kiriting.",
    'Enter a valid %(protocol)s address.': "To'g'ri %(protocol)s manzil kiriting.",
}

HEADER = ('Project-Id-Version: StarHotel\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\n'
          'Content-Transfer-Encoding: 8bit\nLanguage: uz\nPlural-Forms: nplurals=1; plural=0;\n')


def _q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def main():
    here = pathlib.Path(__file__).resolve().parent / 'uz' / 'LC_MESSAGES'
    here.mkdir(parents=True, exist_ok=True)
    po = ['# Generated by locale/build_uz.py - edit that file, not this one.', 'msgid ""', 'msgstr ' + _q(HEADER), '']
    entries = {'': HEADER}
    for k, v in T.items():
        if isinstance(k, tuple):
            po += [f'msgid {_q(k[0])}', f'msgid_plural {_q(k[1])}', f'msgstr[0] {_q(v)}', '']
            entries[k[0] + '\0' + k[1]] = v
        else:
            po += [f'msgid {_q(k)}', f'msgstr {_q(v)}', '']
            entries[k] = v
    (here / 'django.po').write_text('\n'.join(po), encoding='utf-8', newline='\n')

    # GNU .mo: header, the sorted original and translation tables, then the strings themselves.
    keys = sorted(entries, key=lambda s: s.encode('utf-8'))
    ids = [k.encode('utf-8') for k in keys]
    strs = [entries[k].encode('utf-8') for k in keys]
    n = len(keys)
    start = 7 * 4 + 16 * n
    data, otab, ttab = b'', [], []
    for s in ids:
        otab.append((len(s), start + len(data)))
        data += s + b'\0'
    for s in strs:
        ttab.append((len(s), start + len(data)))
        data += s + b'\0'
    out = struct.pack('Iiiiiii', 0x950412de, 0, n, 7 * 4, 7 * 4 + 8 * n, 0, 0)
    for length, off in otab + ttab:
        out += struct.pack('ii', length, off)
    (here / 'django.mo').write_bytes(out + data)
    print(f'{n - 1} messages written to {here}')


if __name__ == '__main__':
    main()
