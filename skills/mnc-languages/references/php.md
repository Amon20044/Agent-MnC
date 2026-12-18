# PHP

**Official docs:** https://www.php.net/manual/en/ · Laravel: https://laravel.com/docs · Symfony: https://symfony.com/doc/current/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default | Notes |
|---|---|---|
| Packages | Composer, `composer.lock` committed for apps | |
| Format | PHP-CS-Fixer or Laravel Pint, following PER Coding Style | |
| Static analysis | PHPStan or Psalm | |
| Tests | PHPUnit or Pest | |
| Docs | PHPDoc | |

**Doc comments:** `/** Summary. @param Type $name ... @return Type @throws Error */`; native types first, PHPDoc for what types cannot say.

**Idioms:** `declare(strict_types=1);`; typed properties and return types; enums and readonly properties; PSR-4 autoloading; prepared statements or the framework's query builder.

**Mistakes models make:** string-built SQL; `mysql_*` functions; missing output escaping; PHP 5 or 7 syntax in a PHP 8 codebase.
