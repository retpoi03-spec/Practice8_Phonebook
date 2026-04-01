
CREATE OR REPLACE PROCEDURE upsert_contact(p_fname VARCHAR, p_lname VARCHAR, p_phone VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM contacts WHERE first_name = p_fname AND last_name = p_lname) THEN
        UPDATE contacts SET phone_number = p_phone WHERE first_name = p_fname AND last_name = p_lname;
    ELSE
        INSERT INTO contacts (first_name, last_name, phone_number) VALUES (p_fname, p_lname, p_phone);
    END IF;
END;
$$;


CREATE OR REPLACE PROCEDURE bulk_insert_contacts(
    p_fnames TEXT[],
    p_lnames TEXT[],
    p_phones TEXT[],
    INOUT bad_records TEXT[]
)
LANGUAGE plpgsql AS $$
DECLARE
    i INT;
BEGIN
    bad_records := ARRAY[]::TEXT[]; 

    FOR i IN 1 .. array_length(p_fnames, 1) LOOP
        -- Проверяем длину номера (больше 5 символов)
        IF length(p_phones[i]) > 5 THEN
            INSERT INTO contacts (first_name, last_name, phone_number)
            VALUES (p_fnames[i], p_lnames[i], p_phones[i])
            ON CONFLICT (phone_number) DO NOTHING;
        ELSE
            bad_records := array_append(bad_records, p_fnames[i] || ' (' || p_phones[i] || ')');
        END IF;
    END LOOP;
END;
$$;


CREATE OR REPLACE PROCEDURE delete_contact(p_identifier VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    DELETE FROM contacts
    WHERE first_name = p_identifier OR phone_number = p_identifier;
END;
$$;