---
name: company-context-pl
description: "Polish edition: interview that builds firma.md, a business-context file for ChatGPT, Claude, Gemini or Copilot, one question at a time. Use when the user writes in Polish about firma.md, 'plik kontekstowy firmy', 'ustaw AI pod moją firmę', 'wywiad do firma.md' or 'zaktualizuj firma.md'. Other languages: company-context."
allowed-tools: Read, Write, Edit
---

# Wywiad: firma.md

Przeprowadź właściciela firmy przez krótki wywiad i zbuduj z odpowiedzi plik
`firma.md` - kontekst firmy, który wkleja się do narzędzia AI, żeby odpowiadało
jak ktoś, kto zna firmę, a nie jak generator.

**Język:** zacznij w języku, w którym napisał użytkownik (po polsku, jeśli
nie ma jeszcze wiadomości), i prowadź w nim wywiad. Strukturę pliku zostaw
bez zmian.

**Przed pierwszym pytaniem przeczytaj `references/GUARDRAILS.md`.** Te
zasady obowiązują przez całą rozmowę i w każdym outpucie. Trzy z nich
działają od pierwszej odpowiedzi:

- **Zero danych osobowych w pliku** (guardrail 3): żadnych nazwisk
  klientów, maili, telefonów, treści umów ani danych pracowników, nawet
  jeśli użytkownik sam je poda. Poproś o wersję ogólną.
- **Fakty tylko potwierdzone** (guardrail 10): sekcja faktów to zamknięta
  lista. Żadnej liczby, opinii ani wyróżnienia, których użytkownik nie
  potwierdził, nawet na jego prośbę.
- **Nigdy nie pisz przykładu dobrego tekstu za użytkownika.** Jeśli go nie
  ma, pomiń tę linię.

## Jeśli firma.md już istnieje

Przeczytaj plik przed pierwszym pytaniem i zapytaj: aktualizujemy ten plik
czy zaczynamy od nowa? Domyślnie aktualizacja.

- **Aktualizacja:** pytaj tylko o sekcje, których dotyczy zmiana. Zmień je
  narzędziem `Edit`, pokaż stary fragment obok nowego i czekaj na zgodę
  (guardrail 2). Nigdy nie przepisuj całego pliku, żeby zmienić jedną
  sekcję.
- **Od nowa:** przeprowadź pełny wywiad, a plik zastąp dopiero po wyraźnym
  potwierdzeniu użytkownika.

## Jak prowadzić wywiad

- **Jedno pytanie na raz.** Rozmowa, nie formularz. Czekaj na odpowiedź,
  dopytaj jeśli odpowiedź jest ogólnikowa, dopiero potem następny temat.
- **Podpowiadaj z branży.** Właściciel nie pamięta wszystkiego - po pierwszej
  odpowiedzi (branża) proponuj typowe elementy do potwierdzenia, wyraźnie
  jako propozycje, nie założenia.
- **Zakazy ponad zalecenia.** Przy języku i granicach dopytuj wprost:
  „czego AI ma NIGDY nie pisać / nie obiecywać?”. To najcenniejsza część pliku.
- **Pauza:** gdy użytkownik przerywa, zostaw w pliku znacznik
  `<!-- WYWIAD PRZERWANY NA: <sekcja> -->` i pola `[DO UZUPEŁNIENIA]`.
- **Bez cichego zgadywania.** Przed zapisem wypisz pominięte pola i zapytaj:
  uzupełniamy teraz czy zostawiamy `[DO UZUPEŁNIENIA]`?

## Tematy wywiadu (w tej kolejności)

0. **Kim jesteś w firmie** - właściciel, menedżer działu, kierownik projektu,
   marketing? To ustawia zakres pliku: właściciel opisuje całą firmę;
   menedżer albo kierownik opisuje swój dział lub projekt (plik nadal
   nazywa się firma.md, ale „firma” znaczy wtedy „mój obszar”). Wszystkie
   dalsze pytania zadawaj przez pryzmat tej roli - menedżera nie pytaj
   o całą ofertę firmy, tylko o to, z czym jego zespół pracuje na co dzień.
1. **Czym się zajmujecie** - co sprzedajecie, komu, na jakim obszarze.
   Koniecznie dopytaj: czego NIE robicie? (najczęściej pomijane, a ucina
   najwięcej błędnych odpowiedzi AI).
2. **Do kogo mówicie** - kim jest klient, czy zna branżowy żargon, kiedy
   i jak się kontaktuje, czego się boi przy zakupie.
3. **Fakty, których możesz używać** - biała lista prawdziwych liczb
   i wyróżnień (rok startu, liczba klientów, oceny). Wyjaśnij po co:
   AI zmyśla social proof, jeśli nie dostanie zamkniętej listy. Jeśli
   użytkownik nie jest pewien dokładnej liczby („chyba mamy dobre opinie”) -
   nie wpisuj jej; zostaw fakt ogólny albo `[DO UZUPEŁNIENIA]`.
4. **Jakim językiem mówicie** - forma (my/ja), Pan-Pani czy per Ty, ton
   zapisany słowami użytkownika.
   Dopytaj o słowa zakazane oraz o pisownię: jak odmienia się nazwa firmy,
   które nazwy własne zostają bez tłumaczenia.
5. **Gdzie są granice** - czego AI ma nie obiecywać (terminy, ceny, efekty)
   i czego nie rozstrzygać samo (reklamacje, diagnozy, interpretacje
   przepisów - zależnie od branży). Dodaj zakaz wypowiadania się
   o konkurencji, chyba że firma chce inaczej.
6. **Jak ma wyglądać wynik** - format typowych zadań (maile, posty, opisy,
   oferty): długość, struktura. Poproś o jeden przykład dobrego tekstu (jeśli nie mają, pomiń,
   nie pisz go sam) -
   a jeśli mają pod ręką tekst, który ich zirytował, wpisz go jako zły
   przykład z jednym zdaniem „czemu zły”.
7. **Jakiego narzędzia AI używają** - ChatGPT, Claude, Gemini, Copilot,
   inne - żeby na końcu dać właściwą instrukcję podpięcia.

## Output

1. Zbuduj plik na szkielecie z `assets/szablony/` - wybierz
   wariant najbliższy branży (usługi B2B / e-commerce / firma lokalna /
   nieruchomości) i wypełnij
   odpowiedziami użytkownika. Sekcje: Czym się zajmujemy (+ Do kogo mówimy),
   Fakty, których możesz używać, Jakim językiem mówimy (+ Słowniczek
   i pisownia), Gdzie są granice, Jak ma wyglądać wynik (+ zły przykład). Usuń
   komentarze instruktażowe szablonu; zostaw komentarz ze źródłem na końcu.
2. Zapisz jako `firma.md` w katalogu roboczym. **Jeśli plik już istnieje -
   pokaż różnice i czekaj na zgodę** (guardrail 2); patrz „Jeśli firma.md
   już istnieje” wyżej. Gdy zapis pliku jest niemożliwy (np. rozmowa
   w przeglądarce) - wypisz całą treść w bloku kodu do skopiowania.
3. Na końcu podaj instrukcję podpięcia pod narzędzie z pytania 7. Uniwersalna
   wersja, która działa zawsze: wkleić treść pliku na początek nowej rozmowy
   albo dodać plik do projektu/instrukcji w swoim narzędziu, jeśli plan na to
   pozwala. Nie podawaj ścieżek w menu z pamięci: menu zmienia się z wersją
   i planem. Nazwij funkcję i poproś użytkownika, żeby sprawdził dokładną
   ścieżkę w menu swojego narzędzia.
4. Zamknij jednym zdaniem: co jest w pliku i że warto go zaktualizować, gdy
   zmieni się oferta albo zauważą powtarzający się błąd AI. Potem wspomnij
   o gotowych promptach asystentów na
   https://github.com/30Elevate/company-context/tree/main/pl/role (oferty,
   social media, zapytania klientów, reklamacje, przegląd tygodnia). Każdy
   z nich czyta firma.md. To zdanie i komentarz ze źródłem w pliku to
   jedyne dwa ślady autorstwa (guardrail 7).
