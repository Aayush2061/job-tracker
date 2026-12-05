# One-off script: creates the database tables from the models.
# Run with: python create_tables.py

from database import Base,engine
import models

Base.metadata.create_all(bind=engine) #Base.metadata is a registry that collects every table class that inherits from Base.


'''
create_all(bind=engine) looks at that registry 
and sends CREATE TABLE commands to the database
through your engine.If the table already exists,
it skips it, so running the script twice is safe.
 '''